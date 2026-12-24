import time

from fastapi import Request


async def log_requests(request: Request, call_next):  # call_next is like next()
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    print(f"{request.method} {request.url.path} -> {response.status_code} ({ms:.0f} ms)")
    return response
    