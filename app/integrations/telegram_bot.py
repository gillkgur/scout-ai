import httpx
import asyncio
import re

from pydantic import ValidationError
from psycopg.errors import UniqueViolation
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from app.models.job import JobCreate
from app.services.job_service import save_job, get_saved_jobs
from app.services.job_extractor import fetch_job_page, extract_job_details
from app.core.config import settings

async def is_authorized(update: Update) -> bool:
    """Allow only the configured Telegram user."""
    return (
        update.effective_user is not None
        and update.effective_user.id == settings.telegram_allowed_user_id
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_authorized(update):
        await update.effective_message.reply_text(
            "Sorry, this bot is private."
        )
        return
    await update.message.reply_text(
        "Hey! I'm Scout, your personal job-hunting assistant. 🚀\n\n"
        "Send me a job posting URL to get started.\n\n"
        "Commands:\n"
        "/jobs - View saved jobs\n"
        "/cancel - Cancel a pending submission"
    )


async def show_jobs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_authorized(update):
        await update.effective_message.reply_text(
            "Sorry, this bot is private."
        )
        return
    jobs = await asyncio.to_thread(get_saved_jobs)

    if not jobs:
        await update.message.reply_text("You haven't saved any jobs yet.")
        return

    lines = ["📋 Your saved jobs:\n"]

    for index, job in enumerate(jobs, start=1):
        title = job["title"] or "Untitled job"
        company = job["company"] or "Company not identified"

        lines.append(
            f"{index}. {title}\n"
            f"   Company: {company}\n"
            f"   Status: {job['status']}\n"
            f"   {job['source_url']}"
        )

    await update.message.reply_text("\n\n".join(lines))


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_authorized(update):
        await update.effective_message.reply_text(
            "Sorry, this bot is private."
        )
        return

    context.user_data.pop("pending_job", None)
    await update.message.reply_text("No problem. Pending job submission cancelled.")


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    if not await is_authorized(update):
        await update.effective_message.reply_text(
            "Sorry, this bot is private."
        )
        return
    message = update.message.text.strip()

    pending_job = context.user_data.get("pending_job")

    if pending_job and message.lower() == "save":
        try:
            job = JobCreate(
                source_url=pending_job["source_url"],
                title=pending_job.get("title"),
                company=pending_job.get("company"),
                location=pending_job.get("location"),
                description=pending_job.get("description"),
                salary=pending_job.get("salary"),
            )
            saved = await asyncio.to_thread(save_job, job)

            context.user_data.pop("pending_job", None)

            await update.message.reply_text(
                f"✅ Job saved successfully!\n\n"
                f"URL: {saved['source_url']}\n"
                f"Status: {saved['status']}\n\n"
                "Send another job URL whenever you're ready."
            )

        except UniqueViolation:
            context.user_data.pop("pending_job", None)
            await update.message.reply_text(
                "You've already saved this job URL!"
            )

        return

    if pending_job and message.lower() == "discard":
        context.user_data.pop("pending_job", None)
        await update.message.reply_text("Job discarded. Nothing was saved.")
        return


    match = re.search(r"https?://\S+", message)

    if match:
        url = match.group(0).rstrip(".,!?)]}")

        try:
            JobCreate(source_url=url)
        except ValidationError:
            await update.message.reply_text(
                "That doesn't look like a valid job URL. Try another link."
            )
            return

        await update.message.reply_text(
            "🔎 Scout is reading the job posting. Give me a moment..."
        )

        try:
            html = await fetch_job_page(url)
            job_details = extract_job_details(html, url)

        except (httpx.HTTPError, ValueError) as exc:
            await update.message.reply_text(
                "I couldn't access that job posting automatically. "
                "The website may block automated requests or require a login.\n\n"
                "You can still save the link, but I'll need to add manual "
                "details later."
            )
            context.user_data["pending_job"] = {
                "source_url": url,
                "title": None,
                "company": None,
                "location": None,
                "description": None,
                "salary": None,
            }
            return

        context.user_data["pending_job"] = job_details

        preview = (
            f"📋 **Job posting found!**\n\n"
            f"**Title:** {job_details['title'] or 'Not identified'}\n"
            f"**Company:** {job_details['company'] or 'Not identified'}\n"
            f"**Location:** {job_details['location'] or 'Not identified'}\n"
            f"**Salary:** {job_details['salary'] or 'Not listed'}\n\n"
            f"**Description:**\n"
            f"{(job_details['description'] or 'Not identified')[:700]}\n\n"
            f"🔗 {url}\n\n"
            "Reply Save or Discard."
        )

        await update.message.reply_text(preview)
        return

    await update.message.reply_text(
        "I'm listening! Send me a job posting URL to get started."
    )


def create_telegram_application(token: str) -> Application:
    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("jobs", show_jobs))
    application.add_handler(CommandHandler("cancel", cancel))

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    return application

