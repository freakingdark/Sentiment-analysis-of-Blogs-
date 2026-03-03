#!/usr/bin/env python
# coding: utf-8

# In[38]:


import importlib
import subprocess
import sys

def install_and_import(package, import_name=None):
    try:
        importlib.import_module(import_name if import_name else package)
        print(f"{package} is already installed.")
    except ImportError:
        print(f"{package} not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"{package} is installed successfully.")
    
    finally:
        globals()[import_name if import_name else package] = importlib.import_module(import_name if import_name else package)


#-- List of required libraray --#
required_packages = [
    ("pandas", None),
    ("openpyxl", None),
    ("numpy", None),
    ("requests", None),
    ("beautifulsoup4", "bs4"),
    ("nltk", None),
    ("lxml", None),
    ("os", None)
]

for package, import_name in required_packages:
    install_and_import(package, import_name)

print("\nAll required libraries are ready.")

#-- downloading tokenizer and stopwords --#
nltk.download('punkt')
nltk.download('punkt_tab')
nltk.download('stopwords')


# In[41]:


#-- libraries --#
import pandas as pd
import numpy as np
import requests
from bs4 import BeautifulSoup
import nltk
import re
import os
from nltk.tokenize import word_tokenize
from nltk.tokenize import sent_tokenize


# In[12]:


#-- reading the list of websites to be scraped --#

file_path = "Input.xlsx"
df = pd.read_excel(file_path)

print("Columns in file:", df.columns.tolist())
print("\nFirst 5 rows:")
print(df.head())
print("\nShape of dataset:", df.shape)

#-- checking if there are required colums in the dataframe

required_columns = ["URL_ID", "URL"]

for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

print("\nRequired have been checked.")


# In[26]:


#-- checking for Nans --#
df = df.dropna(subset=["URL"])
df = df.reset_index(drop=True)
print("\nCleaned dataset shape:", df.shape)

#-- prepping list to scrap --#
url_ids = df["URL_ID"].astype(str).tolist()
urls = df["URL"].tolist()

print("\nTotal URLs to process:", len(urls))


# In[28]:


def extract_article(url):
    try:
        response = requests.get(url, timeout=1000)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "lxml")  
        
        # for extracting the title
        title_tag = soup.find("h1")
        title = title_tag.get_text(strip=True) if title_tag else ""

        # for extracting the article content 
        article_content = soup.find("div", class_="td-post-content")
        
        if not article_content:
            return None, None

        paragraphs = article_content.find_all("p")
        
        clean_paragraphs = []
        for p in paragraphs:
            text = p.get_text(strip=True)
            
            # checking and removing short lines assuming they naybe list/ headings 
            if len(text.split()) < 5:
                continue
            
            clean_paragraphs.append(text)

        article_text = " ".join(clean_paragraphs)

        # Remove URLs that are in the bottom of article
        article_text = re.sub(r'http\S+|www\S+', '', article_text)

        # Normalizing the whitespace in article 
        article_text = re.sub(r'\s+', ' ', article_text).strip()

        return title, article_text

    except Exception as e:
        print(f"Error processing {url}: {e}")
        return None, None

##-- creating an ouput folder for storing the article
output_folder = "extracted_articles"

if not os.path.exists(output_folder):
    os.makedirs(output_folder)


##-- Loop over all 82 articles --#
for url_id, url in zip(url_ids, urls):
    
    print(f"Currently processing the URL: {url_id}")
    
    title, article_text = extract_article(url)
    
    if title and article_text:
        file_path = os.path.join(output_folder, f"{url_id}.txt")
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(title + "\n\n" + article_text)
    else:
        print(f"Skipping {url_id} due to extraction failure.")


# In[29]:


#-- Load Custom StopWords (From Provided Folder) --#

def load_stopwords(folder_path):
    stop_words = set()
    
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        
        with open(file_path, 'r', encoding='latin-1') as f:
            for line in f:
                word = line.strip()
                if word and not word.startswith('|'):
                    stop_words.add(word.lower())
                    
    return stop_words

stop_words = load_stopwords("StopWords")

print("Total custom stopwords loaded:", len(stop_words))


# In[30]:


#-- Load Positive & Negative Words --#

def load_word_list(file_path):
    words = set()
    
    with open(file_path, 'r', encoding='latin-1') as f:
        for line in f:
            word = line.strip()
            if word and not word.startswith(';'):
                words.add(word.lower())
                
    return words

positive_words = load_word_list("MasterDictionary/positive-words.txt")
negative_words = load_word_list("MasterDictionary/negative-words.txt")

print("Positive words:", len(positive_words))
print("Negative words:", len(negative_words))


# In[31]:


positive_words = positive_words - stop_words
negative_words = negative_words - stop_words

print("Positive words after cleaning:", len(positive_words))
print("Negative words after cleaning:", len(negative_words))


# In[34]:


def clean_text(text):
    text = text.lower()
    
    # Remove punctuation and numbers
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    
    tokens = word_tokenize(text)
    
    # Remove custom stopwords
    cleaned_tokens = [word for word in tokens if word not in stop_words]
    
    return cleaned_tokens


# In[51]:


def tokenize_for_readability(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', '', text)
    words = text.split()
    return words


#-- sentiment score (based on the given formulas)

def calculate_sentiment_scores(tokens):
    
    positive_score = sum(1 for word in tokens if word in positive_words)
    negative_score = sum(1 for word in tokens if word in negative_words)

    polarity_score = (positive_score - negative_score) / \
        ((positive_score + negative_score) + 0.000001)

    subjectivity_score = (positive_score + negative_score) / \
        ((len(tokens)) + 0.000001)

    return positive_score, negative_score, polarity_score, subjectivity_score

#- sentence tokenization for readibility

def get_sentences(text):
    return sent_tokenize(text)


#-- syllabus count functions

def count_syllables(word):
    word = word.lower()
    word = re.sub(r'[^a-z]', '', word)

    vowels = "aeiouy"
    syllable_count = 0
    prev_char_was_vowel = False

    for char in word:
        if char in vowels:
            if not prev_char_was_vowel:
                syllable_count += 1
            prev_char_was_vowel = True
        else:
            prev_char_was_vowel = False

    # Remove silent 'e'
    if word.endswith("e"):
        syllable_count -= 1

    if syllable_count <= 0:
        syllable_count = 1

    return syllable_count
    
#-- complex words counts 
def complex_word_count(tokens):
    return sum(1 for word in tokens if count_syllables(word) > 2)

#-- remove personal pronouns

def count_personal_pronouns(text):
    
    pattern = r'\b(I|we|my|ours|us)\b'
    
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    
    # Exclude "US"
    matches = [m for m in matches if m != "US"]
    
    return len(matches)

#-- readibility metrics
def calculate_readability(text):

    sentences = sent_tokenize(text)
    total_sentences = len(sentences)

    words = tokenize_for_readability(text)
    total_words = len(words)

    avg_sentence_length = total_words / total_sentences if total_sentences > 0 else 0

    complex_words = sum(1 for word in words if count_syllables(word) > 2)

    percentage_complex_words = complex_words / total_words if total_words > 0 else 0

    fog_index = 0.4 * (avg_sentence_length + percentage_complex_words)

    return avg_sentence_length, percentage_complex_words, fog_index, complex_words, total_words

    
#-- average word length 
def average_word_length(tokens):
    total_characters = sum(len(word) for word in tokens)
    return total_characters / len(tokens) if tokens else 0


# In[53]:


with open("extracted_articles/TrackerOPS29012026.txt", "r", encoding="utf-8") as f:
    text = f.read()

# --- Sentiment uses cleaned tokens ---
tokens = clean_text(text)
pos, neg, polarity, subjectivity = calculate_sentiment_scores(tokens)

# --- Readability uses full words ---
avg_sentence_length, pct_complex, fog, complex_words, total_words_readability = calculate_readability(text)

# --- Other metrics ---
word_count = len(tokens)  # cleaned word count (for output variable 10)
pronouns = count_personal_pronouns(text)
avg_word_len = average_word_length(tokens)
syllable_per_word = sum(count_syllables(w) for w in tokens) / word_count if word_count > 0 else 0

print("Positive Score:", pos)
print("Negative Score:", neg)
print("Polarity Score:", polarity)
print("Subjectivity Score:", subjectivity)
print("Avg Sentence Length:", avg_sentence_length)
print("Percentage Complex Words:", pct_complex)
print("Fog Index:", fog)
print("Complex Word Count:", complex_words)
print("Word Count (cleaned):", word_count)
print("Total Words (readability):", total_words_readability)
print("Syllable per Word:", syllable_per_word)
print("Personal Pronouns:", pronouns)
print("Avg Word Length:", avg_word_len)


# In[54]:


output_template = pd.read_excel("Output Data Structure.xlsx")

print(output_template.columns.tolist())


# In[55]:


results = []

for url_id in url_ids:
    
    file_path = f"extracted_articles/{url_id}.txt"
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        
        # --- Sentiment ---
        tokens = clean_text(text)
        pos, neg, polarity, subjectivity = calculate_sentiment_scores(tokens)
        
        # --- Readability ---
        avg_sentence_length, pct_complex, fog, complex_words, total_words_readability = calculate_readability(text)
        
        # --- Other Metrics ---
        word_count = len(tokens)
        pronouns = count_personal_pronouns(text)
        avg_word_len = average_word_length(tokens)
        syllable_per_word = sum(count_syllables(w) for w in tokens) / word_count if word_count > 0 else 0
        
        results.append([
            url_id,
            pos,
            neg,
            polarity,
            subjectivity,
            avg_sentence_length,
            pct_complex,
            fog,
            avg_sentence_length,
            complex_words,
            word_count,
            syllable_per_word,
            pronouns,
            avg_word_len
        ])
        
    except Exception as e:
        print(f"Error processing {url_id}: {e}")


# In[56]:


columns = [
    "URL_ID",
    "POSITIVE SCORE",
    "NEGATIVE SCORE",
    "POLARITY SCORE",
    "SUBJECTIVITY SCORE",
    "AVG SENTENCE LENGTH",
    "PERCENTAGE OF COMPLEX WORDS",
    "FOG INDEX",
    "AVG NUMBER OF WORDS PER SENTENCE",
    "COMPLEX WORD COUNT",
    "WORD COUNT",
    "SYLLABLE PER WORD",
    "PERSONAL PRONOUNS",
    "AVG WORD LENGTH"
]
analysis_df = pd.DataFrame(results, columns=columns)


# In[62]:


final_df = df.merge(analysis_df, on="URL_ID")
final_df = final_df[output_template.columns]
output_file = "Final_Output.xlsx"
final_df.to_excel(output_file, index=False)

print("Final DataFrame shape:", final_df.shape)

full_path = os.path.abspath(output_file)
print("Output file saved as:", output_file)
print("Full file location:", full_path)


# In[ ]:




