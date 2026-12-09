from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import logging

from monitor import check_api
from database import (
    create_table,
    save_result,
    get_history,
    register_api,
    get_registered_apis
)

from anomaly import detect_anomaly
from ai_analyzer import analyze_result, generate_ai_analysis


app = FastAPI(
    title="API Performance Monitoring System",
    description="Monitor REST APIs and detect unusual response times",
    version="5.0"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


DEFAULT_APIS = [
    {
        "name": "JSONPlaceholder",
        "url": "https://jsonplaceholder.typicode.com/posts/1"
    },
    {
        "name": "HTTPBin Success",
        "url": "https://httpbin.org/status/200"
    },
    {
        "name": "HTTPBin Server Error",
        "url": "https://httpbin.org/status/500"
    },
    {
        "name": "DummyJSON",
        "url": "https://dummyjson.com/products/1"
    }
]


scheduler = BackgroundScheduler()


class APIRequest(BaseModel):
    name: str
    url: HttpUrl


def get_api_list():

    rows = get_registered_apis()

    return [
        {
            "id": row[0],
            "name": row[1],
            "url": row[2],
            "created_at": row[3]
        }
        for row in rows
    ]


def get_previous_times(url):

    history = get_history()

    times = []

    for row in history:

        if row[2] == url and row[5] is not None:
            times.append(row[5])

    return times


def add_anomaly_result(result):

    if result["response_ms"] is None:

        result["is_anomaly"] = False
        result["z_score"] = 0

        return result

    previous_times = get_previous_times(
        result["url"]
    )

    is_anomaly, z_score = detect_anomaly(
        result["response_ms"],
        previous_times
    )

    result["is_anomaly"] = is_anomaly
    result["z_score"] = z_score

    return result


# Outcomes that mean the API is healthy (add yours if different)
HEALTHY_OUTCOMES = ("success", "ok", "healthy")


def add_analysis(result):
    """Rule analysis for every check; AI analysis only when something is wrong."""

    # Rule-based analysis is cheap, so it runs every time
    try:
        result["analysis"] = analyze_result(result)
    except Exception as e:
        logger.exception("Rule analysis failed for %s", result.get("name"))
        result["analysis"] = f"Rule analysis failed: {e}"

    outcome = str(result.get("outcome", "")).lower()
    has_problem = bool(result.get("is_anomaly")) or outcome not in HEALTHY_OUTCOMES

    # Gemini only runs for problems, which saves quota and avoids rate limits
    if has_problem:
        try:
            result["ai_analysis"] = generate_ai_analysis(result)
        except Exception as e:
            logger.exception("AI analysis failed for %s", result.get("name"))
            result["ai_analysis"] = f"AI analysis failed: {e}"
    else:
        result["ai_analysis"] = None

    return result


def monitor_all_apis():

    apis = get_api_list()

    for api in apis:

        try:

            result = check_api(
                api["name"],
                api["url"]
            )

            result = add_anomaly_result(result)

            result = add_analysis(result)

            save_result(result)

            logger.info(
                "%s | %s | %s ms | Anomaly: %s",
                result["name"],
                result["outcome"],
                result["response_ms"],
                result["is_anomaly"]
            )

        except Exception:

            logger.exception(
                "Monitoring failed for %s",
                api["name"]
            )


@app.on_event("startup")
def startup():

    create_table()

    if not get_registered_apis():

        for api in DEFAULT_APIS:

            register_api(
                api["name"],
                api["url"],
                datetime.now().isoformat()
            )

    if not scheduler.running:

        scheduler.add_job(
            monitor_all_apis,
            "interval",
            seconds=60,
            id="api_monitor",
            replace_existing=True,
            max_instances=1,
            next_run_time=datetime.now()
        )

        scheduler.start()

        logger.info("API monitoring started")


@app.on_event("shutdown")
def shutdown():

    if scheduler.running:
        scheduler.shutdown(wait=False)


@app.get("/")
def home():

    return {
        "message": "API Performance Monitoring System is running",
        "monitoring": "active"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
        "scheduler_running": scheduler.running
    }


@app.post("/register-api")
def register_new_api(request: APIRequest):

    name = request.name.strip()
    url = str(request.url)

    if not name:

        raise HTTPException(
            status_code=400,
            detail="API name cannot be empty"
        )

    for api in get_registered_apis():

        if api[2] == url:

            raise HTTPException(
                status_code=409,
                detail="API already registered"
            )

    register_api(
        name,
        url,
        datetime.now().isoformat()
    )

    return {
        "message": "API registered successfully",
        "name": name,
        "url": url
    }


@app.post("/monitor")
def monitor_api(request: APIRequest):

    result = check_api(
        request.name,
        str(request.url)
    )

    result = add_anomaly_result(result)

    result = add_analysis(result)

    save_result(result)

    return result


@app.post("/monitor-all")
def monitor_all():

    monitor_all_apis()

    return {
        "message": "Monitoring completed",
        "total_apis": len(get_api_list())
    }


@app.get("/history")
def history():

    return get_history()


@app.get("/registered-apis")
def registered_apis():

    apis = get_api_list()

    return {
        "total_apis": len(apis),
        "apis": apis
    }


@app.get("/scheduler-status")
def scheduler_status():

    job = scheduler.get_job("api_monitor")

    return {
        "running": scheduler.running,
        "interval_seconds": 60,
        "next_run": (
            job.next_run_time.isoformat()
            if job and job.next_run_time
            else None
        )
    }