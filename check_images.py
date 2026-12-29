"""Usage: python check_images.py Sound.pdf"""
import sys
import chunker, extract, images, llm, rag

TESTS = [("How does a school bell make sound?", "school-bell"),
         ("Explain how sound is produced by your school bell.", "school-bell"),
         ("Which part vibrates in a drum?", "instruments"),
         ("How do a sitar, flute and drum make sound?", "instruments"),
         ("What is an echo?", "reflection"),
         ("Does sound follow the laws of reflection?", "reflection"),
         ("What happens when a stretched rubber band is plucked?", "rubber-band"),
         ("How does a rubber band produce sound?", "rubber-band"),
         ("What are compressions and rarefactions?", "tuning-fork-wave"),
         ("How does a tuning fork create a sound wave in air?", "tuning-fork-wave"),
         ("What is the speed of sound in air?", None),
         ("What is the audible range of the human ear?", None),
         ("Who won the cricket world cup?", None)]

chunks = chunker.chunk_pages(extract.extract_pages(open(sys.argv[1], "rb").read()))
vectors = llm.embed([c["text"] for c in chunks])
passed = 0
for question, expected in TESTS:
    text, _ = rag.answer(question, chunks, vectors)
    image = images.pick_image(question, text)
    got = image["id"] if image else None
    passed += got == expected
    import config
    keep, t = config.IMG_MIN_SIM, 0
    while t < 200:
        config.IMG_MIN_SIM = t / 100
        if not images.pick_image(question, text): break
        t += 1
    config.IMG_MIN_SIM = keep
    print("       score", (t - 1) / 100 if t else "none")
    print(f"{'PASS' if got == expected else 'FAIL'}  {question}  expected={expected} got={got}")
    print("      ", text.replace("\n", " "))
print(f"image accuracy: {passed}/{len(TESTS)}")
