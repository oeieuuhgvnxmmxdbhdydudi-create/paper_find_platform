import asyncio
from pprint import pprint

async def main():
    try:
        from services import semanticscholar
    except Exception as e:
        print('Import error:', e)
        return

    try:
        papers, next_offset = await semanticscholar.search('machine learning', limit=5)
        print(f'Got {len(papers)} papers from Semantic Scholar (next_offset={next_offset})')
        for p in papers:
            try:
                pprint(p.model_dump() if hasattr(p, 'model_dump') else p.dict())
            except Exception:
                pprint(p)
    except Exception as e:
        print('Search error:', repr(e))

if __name__ == '__main__':
    asyncio.run(main())
