"""Import-this-package-to-register-metrics. `packages.prompts.eval_runner` imports `eval.metrics`
at eval time so the `METRICS` dict is populated.

If you add a new metric module, add an import here.
"""

from eval.metrics import latency_metrics, plan_metrics, reply_metrics  # noqa: F401
