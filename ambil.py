import snscrape.modules.twitter as sntwitter
import json

def get_x_comments(tweet_id, limit=500):
    """
    Mengambil komentar/reply dari sebuah tweet berdasarkan conversation_id
    :param tweet_id: ID tweet target
    :param limit: maksimal jumlah komentar
    :return: list komentar
    """
    query = f"conversation_id:{tweet_id}"
    comments = []

    for i, tweet in enumerate(sntwitter.TwitterSearchScraper(query).get_items()):
        if i >= limit:
            break
        
        comments.append({
            "username": tweet.user.username,
            "name": tweet.user.displayname,
            "content": tweet.content,
            "date": str(tweet.date),
            "tweetId": tweet.id,
            "inReplyTo": tweet.inReplyToTweetId
        })

    return comments


# ===========================
# CONTOH PEMAKAIAN
# ===========================

tweet_id = "1964962795520405987"   # ganti dengan ID tweet target

data = get_x_comments(tweet_id, limit=300)  # ambil 300 komentar

# print ke console
for d in data[:10]:  # tampilkan 10 komentar pertama
    print(d)

# simpan ke file JSON
with open("comments.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)

print("✔️ Selesai! Komentar disimpan ke comments.json")
