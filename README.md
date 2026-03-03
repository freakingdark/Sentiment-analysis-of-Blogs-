# 📰 Sentiment Analysis of Blogs & Readability Metrics

Author: Deepali Pandey  

This project performs large-scale blog scraping, sentiment analysis, and readability assessment using Natural Language Processing (NLP).

The system extracts blog articles from URLs, processes textual data, computes sentiment scores, and evaluates readability metrics such as Fog Index, complex word percentage, and syllable statistics.

---

# 🔹 Project Overview

Objective:

- Scrape blog articles from provided URLs.
- Perform sentiment analysis using custom positive/negative word dictionaries.
- Compute readability metrics.
- Generate structured Excel output following a predefined template.

Input:
- Input.xlsx (URL_ID and URL)
- StopWords folder
- MasterDictionary (positive and negative word lists)
- Output Data Structure.xlsx

Output:
- Extracted article text files
- Final_Output.xlsx (with computed metrics)

---

# 🔹 Pipeline Architecture

1. Read URLs from Excel file.
2. Scrape blog content using requests + BeautifulSoup.
3. Clean and preprocess text.
4. Apply sentiment dictionary scoring.
5. Compute readability metrics.
6. Export structured results to Excel.

---

# 🔹 Technologies Used

- Python
- Pandas
- NumPy
- BeautifulSoup (Web scraping)
- Requests
- NLTK (tokenization & stopwords)
- Regex
- OpenPyXL

---

# 🔹 Web Scraping

The script extracts:

- Title (h1 tag)
- Main article content (div class: td-post-content)
- Cleans short lines and removes URLs
- Saves each article as:
  
  extracted_articles/<URL_ID>.txt

Robust error handling ensures failed URLs are skipped safely.

---

# 🔹 Sentiment Analysis

Sentiment is calculated using custom dictionaries:

- positive-words.txt
- negative-words.txt

Custom stopwords are removed before scoring.

Metrics calculated:

- Positive Score
- Negative Score
- Polarity Score
- Subjectivity Score

Polarity Score formula:

Polarity = (Positive - Negative) / (Positive + Negative)

Subjectivity Score formula:

Subjectivity = (Positive + Negative) / Total Words

---

# 🔹 Readability Metrics

Readability measures include:

- Average Sentence Length
- Percentage of Complex Words
- Fog Index
- Complex Word Count
- Total Word Count
- Syllables per Word
- Personal Pronoun Count
- Average Word Length

Fog Index formula:

Fog Index = 0.4 × (Average Sentence Length + Percentage of Complex Words)

A word is classified as complex if it contains more than 2 syllables.

---

# 🔹 Text Processing Steps

- Convert to lowercase
- Remove punctuation and numbers
- Tokenize words
- Remove custom stopwords
- Count syllables
- Identify personal pronouns (excluding "US")

---

# 🔹 Output Structure

The final dataset includes:

- URL_ID
- Positive Score
- Negative Score
- Polarity Score
- Subjectivity Score
- Avg Sentence Length
- % Complex Words
- Fog Index
- Avg Words Per Sentence
- Complex Word Count
- Word Count
- Syllables per Word
- Personal Pronouns
- Avg Word Length

Saved as:

Final_Output.xlsx

---

# 🔹 Key NLP Concepts Demonstrated

- Web scraping at scale
- Custom dictionary-based sentiment analysis
- Tokenization and text normalization
- Stopword removal
- Readability analysis
- Syllable counting algorithm
- Feature extraction for textual analytics
- Structured data export

---

# 🔹 Installation

Clone repository:

```bash
git clone https://github.com/freakingdark/Sentiment-analysis-of-Blogs-.git
cd Sentiment-analysis-of-Blogs-
