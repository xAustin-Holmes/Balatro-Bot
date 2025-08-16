import praw
import re
import time
import json

# Open and read the JSON file
with open("Jokers.json", "r") as file:
    jokers_dict = json.load(file)


# Reddit API credentials (You can guess why these are blank)
client_id = 'x'
client_secret = 'x'
user_agent = 'x'
username = 'x'
password = 'x'

# Function to find key of given Joker in dictionary.
def find_num_by_joker_name(jokers, search_name):
    for joker in jokers:
        if joker["Joker"] == search_name:
            return joker["Num"]
    return None  # Return None if not found

# Authenticate the bot
reddit = praw.Reddit(client_id=client_id,
                     client_secret=client_secret,
                     user_agent=user_agent,
                     username=username,
                     password=password)

print(f"Authenticated as {reddit.user.me()}")

# Regular expression pattern to match text inside brackets
bracket_pattern = r"\[([^\]]+)\]"

# Watch for mentions of the bot
def reply_to_mentions():
    # Start streaming comments from Reddit
    for comment in reddit.subreddit('Balatro_Bot').stream.comments(skip_existing=True):
        # Ignore comments from Balatro_Bot
        if comment.author == username:
            continue

        # Remove any escape characters (like \) that may have been added
        cleaned_comment = comment.body.replace('\\', '')  # Remove unnecessary slashes
        
        # Extract words inside brackets
        matches = re.findall(bracket_pattern, cleaned_comment)
        
        try:
            # Check if the comment mentions the bot
            if matches:
                print(f"Found a mention in comment by {comment.author}: {cleaned_comment}")

                # Limit the number of matches processed to prevent excessive data
                max_matches = 10  # Adjust this number if necessary
                matches = matches[:max_matches]  # Only keep the first `max_matches` matches
                
                # If there are any matches, process them
                reply_text = f""
                for match in matches:
                    print(f"Found text inside brackets: {match}")
                    
                    num = find_num_by_joker_name(jokers_dict, match)
                    
                    # Skip match if Joker doesn't exist
                    if num == None:
                        continue
                    
                    # Retreive Joker info
                    jokerName = next((item["Joker"] for item in jokers_dict if item["Num"] == num), "Not Found")
                    jokerCost = next((item["Cost"] for item in jokers_dict if item["Num"] == num), "Not Found")
                    jokerRarity = next((item["Rarity"] for item in jokers_dict if item["Num"] == num), "Not Found")
                    jokerEffect = next((item["Effect"] for item in jokers_dict if item["Num"] == num), "Not Found")
                    jokerUnlock = next((item["Unlock Requirement"] for item in jokers_dict if item["Num"] == num), "Not Found")

                    # Add Joker name and info to comment
                    reply_text += f" {match} \n"
                    reply_text += f"- Joker # {num} / 150\n"
                    reply_text += f"- Cost: ${jokerCost}\n"
                    reply_text += f"- Rarity: {jokerRarity}\n"
                    reply_text += f"- Effect: {jokerEffect}\n"
                    reply_text += f"- Unlock Requirement: {jokerUnlock}\n\n"
                    
                # Reply to the comment if needed
                if reply_text != "":
                    comment.reply(reply_text)
                    print(f"Replied to comment by {comment.author}\n")
                else:
                    print(f"No valid jokers, will not reply") 
                
            else:
                print("No text inside brackets found.\n")
            time.sleep(1)  # Add a small delay to avoid hitting rate limits
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)  # Wait before trying again if there's an error

# Run the bot
reply_to_mentions()


# To-Do List:
# Make it so the same joker can't be listed multiple times in one comment
# Beautify comments and prints
# Add picture of Joker to comment
# Make joker names not case sensitive
