from app.core.database import get_connection
from app.models.job import JobCreate


def save_job(job: JobCreate) -> dict:
    query = """
        INSERT INTO public.jobs (
            source_url,
            title,
            company,
            location,
            description,
            salary
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id, source_url, title, company, location,
                  description, salary, status, created_at, updated_at;
    """

    with get_connection() as conn:
        row = conn.execute(
            query,
            (
                str(job.source_url),
                job.title,
                job.company,
                job.location,
                job.description,
                job.salary,
            ),
        ).fetchone()

        return {
            "id": str(row[0]),
            "source_url": row[1],
            "title": row[2],
            "company": row[3],
            "location": row[4],
            "description": row[5],
            "salary": row[6],
            "status": row[7],
            "created_at": row[8].isoformat(),
            "updated_at": row[9].isoformat(),
        }


def get_saved_jobs() -> list[dict]:
    query = """
        SELECT id, source_url, title, company, location,
               description, salary, status, created_at, updated_at
        FROM public.jobs
        ORDER BY created_at DESC;
    """

    with get_connection() as conn:
        rows = conn.execute(query).fetchall()

        return [
            {
                "id": str(row[0]),
                "source_url": row[1],
                "title": row[2],
                "company": row[3],
                "location": row[4],
                "description": row[5],
                "salary": row[6],
                "status": row[7],
                "created_at": row[8].isoformat(),
                "updated_at": row[9].isoformat(),
            }
            for row in rows
        ]
