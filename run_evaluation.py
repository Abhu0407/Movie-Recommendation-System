# from movie_recommender import MovieRecommender

# def main():
#     # Initialize the recommender with the dataset
#     recommender = MovieRecommender('TMDB_movie_dataset_v11.csv')
    
#     # Run evaluation
#     print("\nEvaluating Movie Recommender System...")
#     print("This may take a few minutes...\n")
    
#     results = recommender.evaluate_recommendations()
    
#     # Display results in a formatted way
#     print("Evaluation Results:")
#     print("-" * 50)
#     print(f"F1 Score: {results['f1_score']:.4f}")
#     print(f"Accuracy: {results['accuracy']:.4f}")
#     print(f"Precision: {results['precision']:.4f}")
#     print(f"Recall: {results['recall']:.4f}")
#     print(f"Number of Test Movies: {results['num_test_movies']}")
#     print(f"Coverage: {results['coverage']:.4f}")
#     print("-" * 50)

# if __name__ == "__main__":
#     main() 