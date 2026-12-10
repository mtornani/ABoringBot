from apify import Actor
from .ted import run, ATTRIBUTION

async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        rows = run(inp, log=Actor.log.info)
        if rows:
            await Actor.push_data(rows)
        Actor.log.info(f"Pushed {len(rows)} rows. {ATTRIBUTION}")
        await Actor.set_status_message(f"{len(rows)} award rows. {ATTRIBUTION}")
