
import os

# The API's short read cache would carry mocked results from one test into the
# next, so the tests always talk to the (mocked) database directly.
os.environ["SSN_CACHE_SECONDS"] = "0"
