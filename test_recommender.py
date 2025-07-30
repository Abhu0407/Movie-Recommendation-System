# from movie_recommender import MovieRecommender

# def main():
#     print("Starting the movie recommender system...")
    
#     # Initialize the recommender with the dataset
#     print("Loading the dataset...")
#     recommender = MovieRecommender('TMDB_movie_dataset_v11.csv')
#     print("Dataset loaded successfully!")
    
#     # Test getting recommendations for a movie
#     try:
#         movie_title = "The Dark Knight"
#         print(f"\nGetting recommendations for '{movie_title}'...")
        
#         # First, show details of the selected movie
#         print("\nSelected Movie Details:")
#         print("-" * 50)
#         movie_details = recommender.get_movie_details(movie_title)
#         print(f"Title: {movie_details['title']}")
#         print(f"Genres: {movie_details['genres']}")
#         print(f"Rating: {movie_details['rating']}")
#         print(f"Tagline: {movie_details['tagline']}")
#         print(f"Overview: {movie_details['overview'][:200]}...")
#         print("-" * 50)
        
#         # Get recommendations
#         recommendations = recommender.get_recommendations(
#             title=movie_title,
#             top_n=5,
#             min_rating=7.0
#         )
        
#         print("\nTop 5 Movie Recommendations:")
#         print("-" * 50)
#         for i, movie in enumerate(recommendations, 1):
#             print(f"\n{i}. {movie['title']}")
#             print(f"Similarity Score: {movie['similarity_score']:.2f}")
#             print(f"Rating: {movie['rating']}")
#             print(f"Genres: {movie['genres']}")
#             print(f"Tagline: {movie['tagline']}")
#             print(f"Overview: {movie['overview'][:150]}...")
#             print("-" * 50)
            
#     except ValueError as e:
#         print(f"Error: {e}")
#     except Exception as e:
#         print(f"An unexpected error occurred: {str(e)}")

# if __name__ == "__main__":
#     main() 