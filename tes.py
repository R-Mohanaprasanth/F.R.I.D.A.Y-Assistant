# # # # # # # from memory import get_memories

# # # # # # # print(get_memories("boss"))

# # # # # # # test_memory.py

# # # # # # from memory import save_memory, get_memories

# # # # # # save_memory(
# # # # # #     "boss",
# # # # # #     "BAT Media is my digital marketing agency"
# # # # # # )

# # # # # # print(get_memories("boss"))

# # # # # from memory_manager import auto_save_memory

# # # # # auto_save_memory(
# # # # #     "boss",
# # # # #     "My favorite language is Python"
# # # # # )

# # # # # print("done")

# # # # from friday.conversations import save_message

# # # # save_message(
# # # #     "boss",
# # # #     "user",
# # # #     "Hello FRIDAY"
# # # # )

# # # # print("Saved")

# # # from friday.memory.embeddings import get_embedding

# # # vec = get_embedding(
# # #     "User's startup is Ascendrix"
# # # )

# # # print(len(vec))

# # # tes.py



# # import supabase

# # from friday.memory.embeddings import get_embedding

# # embedding = get_embedding(
# #     "User's startup is Ascendrix"
# # )

# # result = (
# #     supabase.table("memories")
# #     .update({
# #         "embedding": embedding
# #     })
# #     .eq("id", 12)
# #     .execute()
# # )

# # print(result.data)

# from friday.tools.screen_tools import take_screenshot


# print(
#     take_screenshot()
# )

from friday.vision.analyze import analyze_image

print(
    analyze_image(
        "screenshots/latest.png",
        "ESummarize what the developer is working on and what tools they are using."
    )
)