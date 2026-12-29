"""Usage: python calibrate.py Sound.pdf   (also prints hit rate @K)"""
import json, sys
import chunker, extract, llm, rag

chunks = chunker.chunk_pages(extract.extract_pages(open(sys.argv[1], "rb").read()))
vectors = llm.embed([c["text"] for c in chunks])
hits = total = 0
for item in json.load(open("golden.json", encoding="utf-8")):
    found = rag.retrieve(item["q"], chunks, vectors)
    print(f"{found[0][0]:.2f}  {'in ' if item['in_scope'] else 'out'}  {item['q']}")
    if item.get("expect"):  # a phrase copied from the chapter
        total += 1
        if not any(item["expect"].lower() in c["text"].lower() for _, c in found):
            print("      MISS:", item["q"])
        hits += any(item["expect"].lower() in c["text"].lower() for _, c in found)
print(f"chunks: {len(chunks)}; hit rate: {hits}/{total}")
