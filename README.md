# Movie Recommendation System

A content-based movie recommendation system built with Python, Pandas, and scikit-learn. The system uses TF-IDF vectors and cosine similarity to recommend movies based on their content (genres, descriptions, and cast).

## Features

- Content-based recommendations using TF-IDF and cosine similarity
- Filter recommendations by:
  - Minimum rating
  - Genre
  - Release year
- Detailed movie information retrieval
- Modular design for easy integration with web frameworks

## Requirements

- Python 3.7+
- Dependencies listed in `requirements.txt`

## Installation

1. Clone this repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## How to Run

Follow these steps to run the Movie Recommendation System:

1. **Install dependencies** (if not already done):
   ```bash
   pip install -r requirements.txt
   ```

2. **(Optional) Test the recommendation system in the terminal:**
   ```bash
   python test_recommender.py
   ```

3. **Run the web application:**
   ```bash
   python mrs/app.py
   ```
   - This will start a local web server (usually at http://127.0.0.1:5000/).
   - Open this address in your web browser to use the movie recommendation system.

4. **(Optional) Evaluate the system's performance:**
   ```bash
   python run_evaluation.py
   ```
