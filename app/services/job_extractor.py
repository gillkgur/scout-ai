
import httpx
from bs4 import BeautifulSoup
import json

async def fetch_job_page(url: str) -> str:
    """Fetch the HTML content of a public job-posting page."""

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )
    }

    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=20.0,
        headers=headers,
    ) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.text

def extract_job_details(html: str, url: str) -> dict:
    """Extract job details from a job posting's HTML."""

    soup = BeautifulSoup(html, "html.parser")

    job_data = {}

    # Look for structured JobPosting data.
    for script in soup.find_all(
        "script",
        type="application/ld+json",
    ):
        try:
            data = json.loads(script.string or script.get_text())
        except (json.JSONDecodeError, TypeError):
            continue

        candidates = data if isinstance(data, list) else [data]

        for candidate in candidates:
            if not isinstance(candidate, dict):
                continue

            # Some sites place structured data inside @graph.
            graph = candidate.get("@graph", [])
            if isinstance(graph, list):
                candidates.extend(
                    item for item in graph
                    if isinstance(item, dict)
                )

            schema_type = candidate.get("@type", [])
            if isinstance(schema_type, str):
                schema_type = [schema_type]

            if "JobPosting" in schema_type:
                job_data = candidate
                break

        if job_data:
            break

    # Extract company.
    organization = job_data.get("hiringOrganization", {})
    company = (
        organization.get("name")
        if isinstance(organization, dict)
        else None
    )

    # Extract location.
    location = None
    locations = job_data.get("jobLocation", [])

    if isinstance(locations, dict):
        locations = [locations]

    if isinstance(locations, list):
        for item in locations:
            if not isinstance(item, dict):
                continue

            address = item.get("address", {})

            if isinstance(address, dict):
                parts = [
                    address.get("addressLocality"),
                    address.get("addressRegion"),
                    address.get("addressCountry"),
                ]
                location = ", ".join(
                    str(part) for part in parts if part
                )

            if location:
                break

    # Extract description.
    description = job_data.get("description")

    if description:
        description_soup = BeautifulSoup(
            description,
            "html.parser",
        )
        description = description_soup.get_text(
            " ",
            strip=True,
        )

    # Extract salary when available.
    salary = job_data.get("baseSalary")

    if isinstance(salary, dict):
        salary_value = salary.get("value", {})
        if isinstance(salary_value, dict):
            salary = salary_value.get("value")

    # Fall back to page metadata.
    title = (
        job_data.get("title")
        or soup.find("meta", property="og:title")
        and soup.find("meta", property="og:title").get("content")
        or (soup.title.get_text(strip=True) if soup.title else None)
    )

    if not description:
        description_tag = soup.find(
            "meta",
            attrs={"name": "description"},
        )
        if description_tag:
            description = description_tag.get("content")

    return {
        "source_url": url,
        "title": title,
        "company": company,
        "location": location,
        "description": description,
        "salary": str(salary) if salary is not None else None,
    }


import asyncio
import ipaddress
import json
import socket
from urllib.parse import urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup


def validate_public_url(url: str) -> None:
    """Reject URLs that point to private or non-public network addresses."""

    parsed = urlsplit(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Invalid URL.")

    expected_port = 443 if parsed.scheme == "https" else 80

    if parsed.port not in (None, expected_port):
        raise ValueError("Non-standard ports are not allowed.")

    hostname = parsed.hostname

    if hostname.lower() == "localhost" or hostname.lower().endswith(".localhost"):
        raise ValueError("Local addresses are not allowed.")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            expected_port,
            type=socket.SOCK_STREAM,
        )
    except socket.gaierror as exc:
        raise ValueError("Could not resolve the URL hostname.") from exc

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0].split("%")[0])

        if not ip.is_global:
            raise ValueError("Private or non-public addresses are not allowed.")


async def fetch_job_page(url: str) -> str:
    """Fetch a public job page while validating every redirect."""

    current_url = url

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )
    }

    async with httpx.AsyncClient(
        follow_redirects=False,
        timeout=20.0,
        headers=headers,
        trust_env=False,
    ) as client:

        for _ in range(6):
            validate_public_url(current_url)

            response = await client.get(current_url)

            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("location")
                await response.aclose()

                if not location:
                    raise ValueError("The job page returned an invalid redirect.")

                current_url = urljoin(current_url, location)
                continue

            response.raise_for_status()
            return response.text

    raise ValueError("Too many redirects.")

