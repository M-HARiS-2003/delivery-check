# Should this POST be retried?

A publishing API times out. The post might already be live. Sending it again could publish a duplicate.

This small Python decision model shows when a worker should pause and check provider records. It makes no network calls and uses only the standard library.

## Try it with Python 3.11 or newer

~~~sh
python delivery.py timeout
# check provider records before resending

python delivery.py timeout --safe-replay
# retry after backoff

python delivery.py 503 --safe-replay --attempt 3
# stop and review

python -m unittest -v
~~~

## Design decisions

| Result | Decision |
| --- | --- |
| 2xx | Accepted. A 202 can still require a later completion check. |
| Timeout, 408, 429, 500, 502, 503 or 504 | Check provider records unless replay is guaranteed safe. |
| Safe replay on a transient failure | Retry up to three total sends, then stop. |
| Other response | Stop for review. |

Use the safe replay flag only when the provider guarantees deduplication for the same payload and key within its validity window. A locally generated key alone provides no such guarantee.

In a real worker I would persist the request identity before sending, reconcile uncertain outcomes against provider records, and honor Retry-After alongside bounded backoff and jitter. This example only chooses an action. The caller handles persistence, waiting and delivery.
