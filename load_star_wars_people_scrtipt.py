import asyncio
import aiohttp
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from migration_script import Person, DB_URL

API = "https://www.swapi.tech/api/people"

eng = create_async_engine(DB_URL, echo=False)
Session = async_sessionmaker(eng, expire_on_commit=False)
sem = asyncio.Semaphore(5)

async def get_person(sess, url):
    async with sem:
        async with sess.get(url) as res:
            if res.status != 200:
                print("ошибка", res.status, url)
                return None
            d = await res.json()
            p = d["result"]["properties"]
            uid = int(d["result"]["uid"])
            return Person(
                id=uid,
                name=p["name"],
                birth_year=p["birth_year"],
                eye_color=p["eye_color"],
                gender=p["gender"],
                hair_color=p["hair_color"],
                homeworld=p["homeworld"],
                mass=p["mass"],
                skin_color=p["skin_color"],
            )

async def get_urls(sess):
    urls = []
    page = 1
    while True:
        async with sess.get(f"{API}?page={page}&limit=20") as res:
            if res.status != 200:
                break
            d = await res.json()
            r = d.get("results", [])
            if not r:
                break
            for it in r:
                urls.append(it["url"])
            if not d.get("next"):
                break
            page += 1
    return urls

async def main():
    timeout = aiohttp.ClientTimeout(total=15)
    async with aiohttp.ClientSession(timeout=timeout) as s:
        urls = await get_urls(s)
        tasks = [get_person(s, u) for u in urls]
        people = await asyncio.gather(*tasks)
        people = [x for x in people if x is not None]

    async with Session() as db:
        async with db.begin():
            db.add_all(people)
            

    print("Да прибудет Сила с", len(people), "персонажами")

if __name__ == "__main__":
    asyncio.run(main())
