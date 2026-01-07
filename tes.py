from twikit import Client

client = Client('en-US')
client.login(auth_token='YOUR_AUTH_TOKEN')

tweet_id = "12345678901234"
tweet = client.get_tweet_by_id(tweet_id)

for reply in tweet.get_replies():
    print(reply.user.name, reply.text)

