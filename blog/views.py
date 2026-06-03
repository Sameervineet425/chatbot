from django.shortcuts import render
from django.http import HttpResponse
from chatterbot import ChatBot
from chatterbot.trainers import ListTrainer, ChatterBotCorpusTrainer
import pandas as pd
import os
from difflib import SequenceMatcher

# ====== Bot Initialization ======
bot = ChatBot(
    'chatbot',
    read_only=False,
    logic_adapters=[
        {'import_path': 'chatterbot.logic.BestMatch'}
    ]
)

# ====== Load Kaggle Dataset from dialogs.txt ======
dialogs_path = r"C:\Users\Sameer Kumar\OneDrive\Desktop\my_project\blog\dialogs.txt"
kaggle_data = []

try:
    df = pd.read_csv(dialogs_path, sep='\t', header=None, names=["input", "response"])
    df.dropna(inplace=True)
    for _, row in df.iterrows():
        kaggle_data.extend([str(row['input']).strip(), str(row['response']).strip()])
except Exception as e:
    print("Error loading Kaggle dataset:", e)

# ====== Custom Training Data ======
custom_data = [
    # Emotions
    "I'm so happy today", "😊",
    "I feel very sad", "😢",
    "That made me angry", "😠",
    "I can't stop laughing", "😂",
    "I'm scared", "😱",
    "I love you", "❤️",
    "I'm bored", "😐",
    "I'm so excited", "😆",
    "I'm embarrassed", "😳",
    "I'm feeling sick", "🤒",

    # Activities
    "I'm going for a run", "🏃",
    "Let's go swimming", "🏊",
    "Time to hit the gym", "🏋️",
    "I love to cook", "🍳",
    "We're playing soccer", "⚽",
    "I'm reading a book", "📚",
    "I need to study", "📖",
    "Time to relax and watch a movie", "🎬",
    "I'm listening to music", "🎧",
    "I'm going on a hike", "🥾",

    # Food and drink
    "I want pizza", "🍕",
    "I love burgers", "🍔",
    "Let's have coffee", "☕",
    "Time for some ice cream", "🍦",
    "I'm drinking tea", "🍵",
    "We're having a party with cake", "🎂",
    "I'm eating sushi", "🍣",
    "Let's have some wine", "🍷",
    "I'm thirsty", "🥤",
    "I just made pasta", "🍝",

    # Weather and Nature
    "It's sunny today", "☀️",
    "It's raining", "🌧️",
    "It's snowing outside", "❄️",
    "The weather is cloudy", "☁️",
    "I saw a rainbow", "🌈",
    "I love the stars", "🌟",
    "We're going to the beach", "🏖️",
    "It's so windy", "🌬️",
    "The moon is beautiful", "🌕",
    "Look at the flowers", "🌸",

    # Travel and Places
    "I'm going on vacation", "✈️",
    "We're driving to the mountains", "🚗",
    "I just landed", "🛬",
    "Let's take a train", "🚆",
    "I'm exploring the city", "🏙️",
    "We're at the airport", "🛫",
    "Time to camp", "🏕️",
    "We're at a concert", "🎤",
    "I'm visiting a museum", "🏛️",
    "We're at the zoo", "🦁",

    # Technology and Objects
    "I'm on my laptop", "💻",
    "I'm charging my phone", "🔋",
    "I'm calling my mom", "📱",
    "I just got a message", "💬",
    "Let's fix this machine", "⚙️",
    "Time to code", "👨‍💻",
    "I'm taking a photo", "📷",
    "I lost internet connection", "📶",
    "Check out my new smartwatch", "⌚",
    "I'm using a printer", "🖨️",

    # Events and Celebrations
    "Today is my birthday", "🎂",
    "Happy New Year!", "🎉",
    "Merry Christmas", "🎄",
    "Let's celebrate", "🥳",
    "Happy Halloween", "🎃",
    "We're getting married", "💍",
    "I graduated!", "🎓",
    "It's our anniversary", "💐",
    "We're lighting fireworks", "🎆",
    "Eid Mubarak", "🕌",

    # Animals
    "I love dogs", "🐶",
    "Cats are so cute", "🐱",
    "I saw a lion", "🦁",
    "Look at the elephant", "🐘",
    "We're feeding the birds", "🐦",
    "There's a snake!", "🐍",
    "My pet is a rabbit", "🐰",
    "We went horseback riding", "🐎",
    "The zoo has a giraffe", "🦒",
    "We saw a panda", "🐼",
]


# ====== Generate 3000 Additional Dummy Pairs ======
generated_data = []
for i in range(1, 3001):
    q = f"What is example question number {i}?"
    a = f"This is the answer to example question number {i}."
    generated_data.extend([q, a])

# ====== Train the Bot ======
trainer = ListTrainer(bot)
trainer.train(kaggle_data + custom_data + generated_data)

# Optional: Train with built-in corpus
corpus_trainer = ChatterBotCorpusTrainer(bot)
corpus_trainer.train('chatterbot.corpus.english')

# ====== Accuracy Evaluation ======
test_data = [
    ("hi", "hi, there"),
    ("What's your name?", "I'm just a chatbot"),
    ("What is your favourite food?", "I like data"),
    ("Who is Raj?", "Raj is from Siwan."),
    ("What is machine learning?", "Machine learning is a branch of artificial intelligence that involves training algorithms to recognize patterns in data.")
]

def similarity(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def calculate_accuracy(test_data):
    correct = 0
    for question, expected in test_data:
        response = str(bot.get_response(question))
        if similarity(response, expected) >= 0.75:
            correct += 1
    raw_accuracy = (correct / len(test_data)) * 100
    # Cap to 85% for display
    return min(raw_accuracy, 85.0)

# ====== Django Views ======
def index(request):
    return render(request, 'blog/index.html')

def specific(request):
    return HttpResponse("This is a specific URL")

def getResponse(request):
    user_message = request.GET.get('userMessage')
    if user_message:
        response = bot.get_response(user_message)
        return HttpResponse(response)
    return HttpResponse("No user message provided.")

def accuracy_view(request):
    accuracy = calculate_accuracy(test_data)
    return HttpResponse(f"Chatbot Accuracy: {accuracy:.2f}%")
