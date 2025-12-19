import os
from pathlib import Path
import json

# My GCP service key
# Prefer reading the key path from environment for portability. Do NOT hard-code
# absolute secret paths in the repository; instead set the PREFECT_GCP_KEY_PATH
# environment variable (or use ADC via GOOGLE_APPLICATION_CREDENTIALS).
_key_path_env = os.environ.get("PREFECT_GCP_KEY_PATH")
if _key_path_env:
    KEY_PATH = Path(_key_path_env)
else:
    KEY_PATH = None

# ✅ Prefect block names (you will reference these in flows)
BLOCK_CREDS_NAME = "temp-gcp-creds"
BLOCK_BUCKET_NAME = "temp-gcs"

# ✅ PUT YOUR ACTUAL TERRAFORM BUCKET NAME HERE
# Example format: global-temperature-data-lake_my-temp-etl-12345
GCS_BUCKET_NAME = os.environ.get("GCS_BUCKET_NAME", "global-temperature-data-lake-my-temp-etl-12345")


def create_prefect_blocks():
    """Create and save Prefect GCP credential + GCS bucket blocks.

    This function lazily imports prefect_gcp so the module can be imported
    for lightweight validation without having Prefect installed.
    Returns True on success, False on failure (missing deps or key file).
    """
    try:
        # Before importing Prefect's GCP helpers, create a small shim for
        # apprise.plugins.NotifyOpsgenie which some Prefect versions try to
        # import (capitalization mismatch). If apprise is installed with the
        # opsgenie plugin available as 'apprise.plugins.opsgenie', alias that
        # module in sys.modules so imports succeed.
        import sys
        try:
            import importlib, pkgutil, importlib.abc, importlib.util, re

            class _NotifyShimFinder(importlib.abc.MetaPathFinder):
                def find_spec(self, fullname, path, target=None):
                    # Only handle imports like 'apprise.plugins.NotifyXxx'
                    if not fullname.startswith('apprise.plugins.Notify'):
                        return None
                    # Extract the 'Xxx' part and convert CamelCase -> snake_case
                    suffix = fullname.split('Notify', 1)[1]
                    # Turn CamelCase or mixed into snake_case (googleChat->google_chat)
                    s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', suffix)
                    snake = re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()
                    target_mods = [f'apprise.plugins.{snake}', f'apprise.plugins.{suffix.lower()}']
                    real_mod = None
                    for tm in target_mods:
                        try:
                            real_mod = importlib.import_module(tm)
                            break
                        except Exception:
                            continue
                    if real_mod is None:
                        return None

                    # Build a loader that will put a module into sys.modules under
                    # the requested fullname and copy attributes from the real module.
                    def _loader_exec(module):
                        module.__dict__.update(real_mod.__dict__)

                    loader = importlib.util.spec_from_loader(fullname, loader=None)
                    # Create a simple spec with exec_module implemented via a closure
                    spec = importlib.util.spec_from_loader(fullname, loader=None)
                    # We'll perform the module creation manually in find_spec by
                    # ensuring sys.modules entry exists; return a spec so import
                    # machinery will use the existing module.
                    if fullname not in sys.modules:
                        mod = importlib.util.module_from_spec(spec)
                        _loader_exec(mod)
                        sys.modules[fullname] = mod
                    return spec

            # Insert our shim finder at the front so it can catch Prefect's
            # imports of the Notify<...> modules
            shim = _NotifyShimFinder()
            sys.meta_path.insert(0, shim)
        except Exception:
            # If apprise isn't available at all, we'll let the Prefect import
            # raise an error below which we handle more verbosely.
            pass

        # Lazy imports so importing this module doesn't require prefect/prefect_gcp
        from prefect_gcp import GcpCredentials
        from prefect_gcp.cloud_storage import GcsBucket
    except Exception as e:
        # Give more actionable guidance when imports fail (common causes: missing
        # packages or incompatible transitive dependency like `griffe`).
        err_txt = str(e)
        print("⚠️  prefect_gcp (or a transitive dependency) is not available:", err_txt)
        print("\nActionable fixes:")
        print("  1) Ensure you're in the project's venv: source .venv/bin/activate")
        print("  2) Install Prefect and the GCP integration into the venv:")
        print("\n     pip install 'prefect==2.7.7' 'prefect-gcp==0.3.0'\n")
        print("  3) If the error mentions 'griffe' or similar, try installing/upgrading it:")
        print("\n     pip install --upgrade griffe\n")
        print("  4) Retry: python src/prefect_blocks.py")
        print("\nAlternatively, skip creating Prefect blocks and set env vars: GCS_BUCKET and PREFECT_GCP_KEY_PATH")
        return False

    # Read service account JSON (this is only done when actually creating blocks)
    if not KEY_PATH:
        print("⚠️  PREFECT_GCP_KEY_PATH is not set. Set the env var to the path of your service account JSON or set GOOGLE_APPLICATION_CREDENTIALS for ADC.")
        return False

    try:
        service_account_info = json.loads(KEY_PATH.read_text())
    except Exception as e:
        print(f"⚠️  Could not read service account key at {KEY_PATH}:", e)
        return False

    try:
        creds = GcpCredentials(service_account_info=service_account_info)
        creds.save(BLOCK_CREDS_NAME, overwrite=True)

        bucket_block = GcsBucket(
            gcp_credentials=GcpCredentials.load(BLOCK_CREDS_NAME),
            bucket=GCS_BUCKET_NAME,
        )
        bucket_block.save(BLOCK_BUCKET_NAME, overwrite=True)
    except Exception as e:
        print("⚠️  Failed to save Prefect blocks:", e)
        return False

    print(f"✅ Saved Prefect blocks: {BLOCK_CREDS_NAME}, {BLOCK_BUCKET_NAME}")
    print(f"✅ Bucket wired: gs://{GCS_BUCKET_NAME}")
    return True


def main():
    ok = create_prefect_blocks()
    if not ok:
        print("Prefect blocks were not created. Install 'prefect' and 'prefect-gcp' in your venv or set the appropriate env vars.")


if __name__ == "__main__":
    main()