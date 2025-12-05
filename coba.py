import tweepy
from function import get_key
import requests

# Masukkan kredensial kamu di sini
bearer = get_key("bearer")
consumer_key = get_key("consumer_key")
consumer_secret = get_key("consumer_secret")
access_token = get_key("access_token")
access_token_secret = get_key("access_token_secret")

# # print(consumer_key, consumer_secret, access_token, access_token_secret)

# # auth = tweepy.OAuth1UserHandler(consumer_key, consumer_secret, access_token, access_token_secret)
# # api = tweepy.API(auth, wait_on_rate_limit=True)

# tweet_id = '1964962795520405987'  # ganti dengan ID tweet yang kamu inginkan

# # replies = []
# # for tweet in tweepy.Cursor(api.search_tweets, q='to:{}'.format(tweet_id), since_id=tweet_id, tweet_mode='extended').items(1000):
# #     if tweet.in_reply_to_status_id_str == tweet_id:
# #         replies.append(tweet)

# # for reply in replies:
# #     print(reply.user.screen_name, reply.full_text)

# response = requests.get(f'https://api.x.com/2/tweets/{tweet_id}', headers={
#     "Authorization":f'Bearer {bearer}'
# })

# print(response.json())


auth = tweepy.OAuth1UserHandler(consumer_key, consumer_secret, access_token, access_token_secret)
api = tweepy.API(auth, wait_on_rate_limit=True)

tweet_id = '1234567890'  # ganti dengan ID tweet yang kamu inginkan

replies = []
for tweet in tweepy.Cursor(api.search_tweets, q='to:{}'.format(tweet_id), since_id=tweet_id, tweet_mode='extended').items(1000):
    if tweet.in_reply_to_status_id_str == tweet_id:
        replies.append(tweet)

for reply in replies:
    print(reply.user.screen_name, reply.full_text)