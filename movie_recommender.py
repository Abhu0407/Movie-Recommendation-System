import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.metrics import f1_score, accuracy_score
from typing import List, Dict, Union, Optional

class MovieRecommender:
    """
    A content-based movie recommendation system using TF-IDF and cosine similarity.
    
    This class provides functionality to:
    1. Load and preprocess movie data
    2. Generate recommendations based on movie content
    3. Filter recommendations by various criteria
    """
    
    def __init__(self, data_path: str):
        """
        Initialize the MovieRecommender with movie data.
        
        Args:
            data_path (str): Path to the CSV file containing movie data
        """
        # Load only first 1000 movies for faster processing
        self.data = pd.read_csv(data_path, nrows=1000)
        print(f"Loaded {len(self.data)} movies from dataset")
        print("Columns in dataset:", self.data.columns.tolist())
        
        self.tfidf_matrix = None
        self.tfidf_vectorizer = None
        self._prepare_data()
        
    def _prepare_data(self) -> None:
        """
        Prepare the data for recommendation by:
        1. Combining relevant features into a single text column
        2. Creating TF-IDF vectors
        """
        print("Preparing data...")
        # Combine relevant features into a single text column
        self.data['combined_features'] = self.data['genres'].fillna('') + ' ' + \
                                       self.data['overview'].fillna('') + ' ' + \
                                       self.data['keywords'].fillna('') + ' ' + \
                                       self.data['tagline'].fillna('')
        
        print("Creating TF-IDF vectors...")
        # Initialize and fit TF-IDF vectorizer with a max_features limit
        self.tfidf_vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.data['combined_features'])
        print("Data preparation complete!")
        
    def get_recommendations(
        self,
        title: str,
        top_n: int = 10,
        min_rating: Optional[float] = None,
        genre: Optional[str] = None,
        year: Optional[int] = None
    ) -> List[Dict[str, Union[str, float]]]:
        """
        Get movie recommendations based on content similarity.
        
        Args:
            title (str): Title of the movie to get recommendations for
            top_n (int): Number of recommendations to return
            min_rating (float, optional): Minimum rating threshold
            genre (str, optional): Filter by specific genre
            year (int, optional): Filter by release year
            
        Returns:
            List[Dict]: List of recommended movies with their details
        """
        # Find the movie index
        movie_idx = self.data[self.data['title'].str.lower() == title.lower()].index
        if len(movie_idx) == 0:
            raise ValueError(f"Movie '{title}' not found in the dataset")
        
        print(f"Finding recommendations for '{title}'...")
        # Calculate similarity scores
        similarity_scores = cosine_similarity(self.tfidf_matrix[movie_idx[0]], self.tfidf_matrix)
        similarity_scores = similarity_scores.flatten()
        
        # Get top similar movies
        similar_movies_idx = similarity_scores.argsort()[::-1][0:top_n+1]
        
        # Create recommendations
        recommendations = []
        for idx in similar_movies_idx:
            movie = self.data.iloc[idx]
            
            # Apply filters if specified
            if min_rating and movie['vote_average'] < min_rating:
                continue
            if genre and genre.lower() not in movie['genres'].lower():
                continue
            if year and pd.to_datetime(movie['release_date']).year != year:
                continue
                
            recommendations.append({
                'title': movie['title'],
                'similarity_score': similarity_scores[idx],
                'rating': movie['vote_average'],
                'genres': movie['genres'],
                'release_date': movie['release_date'],
                'overview': movie['overview'],
                'tagline': movie['tagline']
            })
            
        return recommendations[:top_n]
    
    def get_movie_details(self, title: str) -> Dict[str, Union[str, float]]:
        """
        Get detailed information about a specific movie.
        
        Args:
            title (str): Title of the movie
            
        Returns:
            Dict: Movie details
        """
        movie = self.data[self.data['title'].str.lower() == title.lower()]
        if len(movie) == 0:
            raise ValueError(f"Movie '{title}' not found in the dataset")
            
        return {
            'title': movie['title'].iloc[0],
            'overview': movie['overview'].iloc[0],
            'genres': movie['genres'].iloc[0],
            'rating': movie['vote_average'].iloc[0],
            'release_date': movie['release_date'].iloc[0],
            'tagline': movie['tagline'].iloc[0],
            'keywords': movie['keywords'].iloc[0]
        }
    
    def evaluate_recommendations(self, test_size: float = 0.2) -> Dict[str, float]:
        """
        Evaluate the recommendation system using F1 score and accuracy.
        
        Args:
            test_size (float): Proportion of movies to use for testing (default: 0.2)
            
        Returns:
            Dict[str, float]: Dictionary containing evaluation metrics including:
                - f1_score: Average F1 score across test movies
                - accuracy: Average accuracy across test movies
                - precision: Average precision across test movies
                - recall: Average recall across test movies
                - num_test_movies: Number of movies used for testing
                - coverage: Proportion of test movies that could be evaluated
        """
        # Split data into train and test sets
        test_indices = np.random.choice(len(self.data), 
                                      size=int(len(self.data) * test_size), 
                                      replace=False)
        train_indices = np.array([i for i in range(len(self.data)) if i not in test_indices])
        
        # Initialize metrics
        f1_scores = []
        accuracies = []
        precisions = []
        recalls = []
        evaluated_movies = 0
        
        for test_idx in test_indices:
            test_movie = self.data.iloc[test_idx]
            test_genres = set(test_movie['genres'].lower().split('|'))
            
            # Skip movies with no genres
            if not test_genres:
                continue
                
            # Get recommendations for test movie
            try:
                recommendations = self.get_recommendations(test_movie['title'], top_n=10)
                
                # Calculate true positives, false positives, and false negatives
                true_positives = 0
                false_positives = 0
                false_negatives = 0
                
                for rec in recommendations:
                    rec_genres = set(rec['genres'].lower().split('|'))
                    # Count shared genres
                    shared_genres = test_genres.intersection(rec_genres)
                    true_positives += len(shared_genres)
                    false_positives += len(rec_genres - test_genres)
                    false_negatives += len(test_genres - rec_genres)
                
                # Calculate precision and recall
                precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
                recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
                
                # Calculate F1 score
                f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
                f1_scores.append(f1)
                precisions.append(precision)
                recalls.append(recall)
                
                # Calculate accuracy (proportion of correct genre predictions)
                total_predictions = true_positives + false_positives + false_negatives
                accuracy = true_positives / total_predictions if total_predictions > 0 else 0
                accuracies.append(accuracy)
                
                evaluated_movies += 1
                
            except ValueError:
                # Skip movies that can't be found in the dataset
                continue
        
        # Calculate average metrics
        avg_f1 = np.mean(f1_scores)
        avg_accuracy = np.mean(accuracies)
        avg_precision = np.mean(precisions)
        avg_recall = np.mean(recalls)
        coverage = evaluated_movies / len(test_indices)
        
        return {
            'f1_score': avg_f1,
            'accuracy': avg_accuracy,
            'precision': avg_precision,
            'recall': avg_recall,
            'num_test_movies': evaluated_movies,
            'coverage': coverage
        } 