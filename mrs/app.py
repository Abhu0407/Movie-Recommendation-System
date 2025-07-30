import sys
import os
from flask import Flask, render_template, request, jsonify, session
import requests
import pandas as pd
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from movie_recommender import MovieRecommender

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Initialize the movie recommender
csv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'TMDB_movie_dataset_v11.csv')
recommender = MovieRecommender(csv_path)

def fetch_poster(movie_title):
    try:
        movie = recommender.data[recommender.data['title'] == movie_title]
        if not movie.empty and 'poster_path' in movie.columns:
            poster_path = movie['poster_path'].iloc[0]
            if pd.notna(poster_path):
                return "https://image.tmdb.org/t/p/w500/" + poster_path
        return "/static/default_poster.jpg"
    except Exception as e:
        print(f"Error fetching poster: {e}")
        return "/static/default_poster.jpg"

def get_popular_movies():
    # Get top 10 movies by rating
    popular_movies = recommender.data.nlargest(10, 'vote_average')['title'].tolist()
    posters = [fetch_poster(movie) for movie in popular_movies]
    return popular_movies, posters

def recommend(movie):
    try:
        recommendations = recommender.get_recommendations(
            title=movie,
            top_n=10,
            min_rating=7.0
        )
        recommended_movie_names = [movie['title'] for movie in recommendations]
        recommended_movie_posters = [fetch_poster(movie['title']) for movie in recommendations]
        return recommended_movie_names, recommended_movie_posters
    except Exception as e:
        print(f"Error getting recommendations: {e}")
        return [], []

@app.route('/')
def home():
    # Initialize session storage if not exists
    if 'liked_movies' not in session:
        session['liked_movies'] = []
    if 'watch_later_movies' not in session:
        session['watch_later_movies'] = []
    if 'searched_movies' not in session:
        session['searched_movies'] = []
    
    # Combine all movies from history
    history_movies = []
    history_movies.extend(session['liked_movies'])
    history_movies.extend(session['watch_later_movies'])
    history_movies.extend(session['searched_movies'])
    
    if history_movies:
        # Get recommendations based on history
        all_movies = []
        all_posters = []
        
        # Get recommendations for each movie in history
        for movie in history_movies:
            try:
                recommendations = recommender.get_recommendations(
                    title=movie,
                    top_n=5,  # Get 5 recommendations per movie
                    min_rating=7.0
                )
                for rec in recommendations:
                    if rec['title'] not in all_movies and rec['title'] not in history_movies:
                        all_movies.append(rec['title'])
                        all_posters.append(fetch_poster(rec['title']))
            except Exception as e:
                print(f"Error getting recommendations for {movie}: {e}")
                continue
        
        # If we got recommendations, use them
        if all_movies:
            # Limit to top 10 recommendations
            all_movies = all_movies[:10]
            all_posters = all_posters[:10]
        else:
            # If no recommendations, fall back to popular movies
            all_movies, all_posters = get_popular_movies()
    else:
        # If no history, show popular movies
        all_movies, all_posters = get_popular_movies()
    
    return render_template('index.html', 
                         recommendations=all_movies, 
                         posters=all_posters,
                         liked_movies=session['liked_movies'],
                         watch_later_movies=session['watch_later_movies'])

@app.route('/search', methods=['GET', 'POST'])
def search():
    if request.method == 'POST':
        search_term = request.form.get('search_term', '').lower()
        matching_movies = recommender.data[recommender.data['title'].str.lower().str.contains(search_term)]['title'].tolist()
        
        # Initialize searched_movies in session if not exists
        if 'searched_movies' not in session:
            session['searched_movies'] = []
            
        # Add only the first matching movie to searched_movies if not already there
        if matching_movies:  # Check if there are any matching movies
            first_movie = matching_movies[0]  # Get the first movie
            if first_movie not in session['searched_movies']:  # Check if it's not already in history
                session['searched_movies'].insert(0, first_movie)  # Add at the beginning
                session.modified = True
            
        return jsonify({'movies': matching_movies[:10]})
    return render_template('search.html')

@app.route('/like_movie', methods=['POST'])
def like_movie():
    try:
        movie = request.form.get('movie')
        if not movie:
            return jsonify({'success': False, 'message': 'No movie provided'}), 400
            
        if 'liked_movies' not in session:
            session['liked_movies'] = []
            
        if movie not in session['liked_movies']:
            session['liked_movies'].append(movie)
            session.modified = True
            return jsonify({'success': True, 'message': 'Movie liked successfully'})
        else:
            return jsonify({'success': False, 'message': 'Movie already liked'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/watch_later', methods=['POST'])
def watch_later():
    try:
        movie = request.form.get('movie')
        if not movie:
            return jsonify({'success': False, 'message': 'No movie provided'}), 400
            
        if 'watch_later_movies' not in session:
            session['watch_later_movies'] = []
            
        if movie not in session['watch_later_movies']:
            session['watch_later_movies'].append(movie)
            session.modified = True
            return jsonify({'success': True, 'message': 'Movie added to watch later'})
        else:
            return jsonify({'success': False, 'message': 'Movie already in watch later'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/get_recommendations', methods=['POST'])
def get_recommendations():
    movie = request.form.get('movie')
    recommendations, posters = recommend(movie)
    return jsonify({
        'recommendations': recommendations,
        'posters': posters
    })

@app.route('/get_streaming_link', methods=['POST'])
def get_streaming_link_route():
    try:
        movie = request.form.get('movie')
        if not movie:
            return jsonify({'success': False, 'message': 'No movie provided'}), 400
            
        # URL encode the movie title
        encoded_title = requests.utils.quote(movie)
        # Return a JustWatch search link
        streaming_link = f"https://www.justwatch.com/us/search?q={encoded_title}"
        
        return jsonify({
            'success': True,
            'streaming_link': streaming_link
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/history')
def history():
    # Initialize session storage if not exists
    if 'liked_movies' not in session:
        session['liked_movies'] = []
    if 'watch_later_movies' not in session:
        session['watch_later_movies'] = []
    if 'searched_movies' not in session:
        session['searched_movies'] = []
    
    # Get posters for liked movies
    liked_posters = [fetch_poster(movie) for movie in session['liked_movies']]
    # Get posters for watch later movies
    watch_later_posters = [fetch_poster(movie) for movie in session['watch_later_movies']]
    # Get posters for searched movies (show only last 10 searches, newest first)
    recent_searches = list(reversed(session['searched_movies']))[:10]
    searched_posters = [fetch_poster(movie) for movie in recent_searches]
    
    return render_template('history.html',
                         liked_movies=session['liked_movies'],
                         watch_later_movies=session['watch_later_movies'],
                         searched_movies=recent_searches,
                         liked_posters=liked_posters,
                         watch_later_posters=watch_later_posters,
                         searched_posters=searched_posters)

@app.route('/delete_liked_movie', methods=['POST'])
def delete_liked_movie():
    try:
        movie = request.form.get('movie')
        if not movie:
            return jsonify({'success': False, 'message': 'No movie provided'}), 400
            
        if 'liked_movies' in session and movie in session['liked_movies']:
            session['liked_movies'].remove(movie)
            session.modified = True
            return jsonify({'success': True, 'message': 'Movie removed from liked movies'})
        else:
            return jsonify({'success': False, 'message': 'Movie not found in liked movies'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/delete_watch_later_movie', methods=['POST'])
def delete_watch_later_movie():
    try:
        movie = request.form.get('movie')
        if not movie:
            return jsonify({'success': False, 'message': 'No movie provided'}), 400
            
        if 'watch_later_movies' in session and movie in session['watch_later_movies']:
            session['watch_later_movies'].remove(movie)
            session.modified = True
            return jsonify({'success': True, 'message': 'Movie removed from watch later'})
        else:
            return jsonify({'success': False, 'message': 'Movie not found in watch later'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/delete_searched_movie', methods=['POST'])
def delete_searched_movie():
    try:
        movie = request.form.get('movie')
        if not movie:
            return jsonify({'success': False, 'message': 'No movie provided'}), 400
            
        if 'searched_movies' in session and movie in session['searched_movies']:
            session['searched_movies'].remove(movie)
            session.modified = True
            return jsonify({'success': True, 'message': 'Movie removed from search history'})
        else:
            return jsonify({'success': False, 'message': 'Movie not found in search history'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
