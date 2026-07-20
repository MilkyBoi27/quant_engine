import asyncio


async def retry(
    function,
    retries=5,
    delay=1
):

    for attempt in range(retries):

        try:

            return await function()

        except Exception:

            if attempt == retries - 1:
                raise

            await asyncio.sleep(delay)

            delay *= 2