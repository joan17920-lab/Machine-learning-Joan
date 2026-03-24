import numpy as np
import pandas as pd
import os
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors
from sklearn.cluster import KMeans

# Creat class 
class MovieRecommender:
    def __init__(self,path = None):
        if path is None:
            path = os.path.join(os.getcwd(),'Labb_Filmrekommendationer','ml_latest')
        self.path = path

        self.is_trainde = False
        self._load_data()
        self._prepare_features()
        self._train_models()
        self.is_trainde = True

    # Load data and clean
    def _load_data(self):
        
        self.movies = pd.read_csv(os.path.join(self.path,'movies.csv'))
        self.tags = pd.read_csv(os.path.join(self.path,'tags.csv'))
        self.ratings = pd.read_csv(os.path.join(self.path,'ratings.csv'))
        self.links = pd.read_csv(os.path.join(self.path,'links.csv'))
        self.tags= self.tags.dropna()
        self.movies['genres_clean'] = self.movies['genres'].str.replace('|',' ',regex=False)
        self.ratings = self.ratings.drop(['timestamp'], axis=1)
        self.movies=self.movies.merge(self.links,on="movieId",how="left")
        self.title_to_id = dict(zip(self.movies['title'],self.movies['movieId']))
        self.id_to_title = dict(zip(self.movies['movieId'],self.movies['title']))

        # Creat dict of movie details
        self.movie_details ={}  
        for _, row in self.movies.iterrows():
            movieid = row['movieId']
            self.movie_details[movieid] = {'title':row['title'],
                                           'genres': row['genres'],
                                            'imdb_id': row.get('imdbId', None),
                                            'tmdb_id': row.get('tmdbId', None)}
    
    # Prepare features
    def _prepare_features(self):
        tags_grouped = (self.tags.groupby("movieId")["tag"].apply(lambda x: " ".join(x.astype(str))).reset_index())
        self.movies_tags = pd.merge(self.movies,tags_grouped,on='movieId',how='outer')
        self.movies_tags['tag']= self.movies_tags['tag'].fillna('')
        self.movies_tags['feature'] = (self.movies_tags['genres_clean'] +' '+self.movies_tags['tag'])
    
        # TF-IDF
        self.tfidf_vectorizer = TfidfVectorizer(max_features=50000,ngram_range=(2,3))
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.movies_tags['feature'])
        self.title_to_idx = pd.Series(self.movies.index, index=self.movies_tags['title']).drop_duplicates()

        # Collaborative filtering
        x = self.ratings.groupby("userId").count()["rating"] > 100
        expert_users = x[x].index
        filtered_user_ratings = self.ratings[self.ratings["userId"].isin(expert_users)]

        y = filtered_user_ratings.groupby("movieId").count()["rating"] > 50
        famous_movies = y[y].index

        self.famous_ratings = filtered_user_ratings[filtered_user_ratings["movieId"].isin(famous_movies)]

        #Creat sparse matrix
        user_cat = self.famous_ratings["userId"].astype("category").cat  
        movie_cat = self.famous_ratings["movieId"].astype("category").cat
        self.user_codes = user_cat.codes.values                     
        self.movie_codes = movie_cat.codes.values
        self.collab_ratings = self.famous_ratings['rating'].values
        
        self.movie_mapping = dict(enumerate(movie_cat.categories))
        
        self.reverse_movies = {i:j for j, i in self.movie_mapping.items()}

        self.collab_matrix = csr_matrix((self.collab_ratings, (self.movie_codes,self.user_codes)))
        
    # KNN model
    def _train_models(self):

        self.tfidf_knn = NearestNeighbors(metric='cosine',algorithm='brute', n_neighbors=10)
        self. tfidf_knn.fit(self.tfidf_matrix)

        self.collab_knn = NearestNeighbors(metric='cosine',algorithm='brute', n_neighbors=10)
        self.collab_knn.fit(self.collab_matrix)


    def get_links(self,moveid):
        details = self.movie_details.get (moveid, {})

        links = {}
        if details.get('imdb_id'):
            imdb_str = str(int(details['imdb_id']))
            links['imdb'] = f"https://www.imdb.com/title/tt{imdb_str}/"
                
        if details.get('tmdb_id') and not pd.isna(details['tmdb_id']):
            tmdb_id = int(details['tmdb_id'])
            links['tmdb'] = f"https://www.themoviedb.org/movie/{tmdb_id}"
            
        return links

    def get_movie_details(self,title):
        movie_id = self.title_to_id.get(title)
        if not movie_id:
            return None
        
        details = self.movie_details.get(movie_id, {})
        details['links'] = self.get_links(movie_id)
        details['movieId'] = movie_id
        return details

    def check_movie(self,title):
        if title not in self.movies['title'].values:
            print('Movie not found')
            matches = self.movies[self.movies['title'].str.contains(title[:10], case=False, na=False)]['title'].head(5).tolist()
            return False, matches
        
        return True, []
    
    def search_movies(self,query,limit=10):
        if not query:
            return[]
        mask = self.movies['title'].str.contains(query, case=False, na=False)
        matches = self.movies.loc[mask, 'title'].head(limit).tolist()
        return matches
        
    # Recommend with TF-IDF:
    def recommend_tfidf(self,title,n= 5):
        
        idx = self.title_to_idx[title]  
        target = self.tfidf_matrix[idx].reshape(1,-1)
        distances,indices = self.tfidf_knn.kneighbors(target, n_neighbors = n+1)
        
        similar_indices = indices[0][1:]
        similar_movies =[]
        for movie_idx in similar_indices:
                movie_title = self.movies_tags.iloc[movie_idx]['title']
                movie_id = self.title_to_id.get(movie_title)
                details = self.get_movie_details(movie_title)
                similar_movies.append({'title': movie_title,'movieId': movie_id,'links': details['links'] if details else {},'similarity': 1 - distances[0][list(similar_indices).index(movie_idx) + 1],})
        
        return similar_movies

    # Recommed with TF-IDF and KMeans as optimation
    def recommend_cluster(self,title,n= 5):
        
        idx = self.title_to_idx[title]  
        target = self.tfidf_matrix[idx].reshape(1,-1)
        distance,indices = self.tfidf_knn.kneighbors(target, n_neighbors=20)
        candidat_indices = indices.flatten()[1:]
        candidat_distances = distance.flatten()[1:]
        candidat_vectors = self.tfidf_matrix[candidat_indices]
        n_clusters = min(n, len(candidat_indices))
        if n_clusters <= 0:
            return []
        kmenas = KMeans(n_clusters=n_clusters, n_init=10)

        cluster = kmenas.fit_predict(candidat_vectors)
        recommendations =[]
            
        for cluster_id in range(n_clusters):
            cluster_movies = [(candidat_indices[i],candidat_distances[i]) for i in range(len(candidat_indices)) if cluster[i] == cluster_id]

            if cluster_movies:
                best_idx, best_dist = min(cluster_movies, key=lambda x: x[1])
                movie_title = self.movies_tags.iloc[best_idx]['title']
                movie_id = self.title_to_id.get(movie_title)
                details = self.get_movie_details(movie_title)
            recommendations.append({'title': movie_title,'movieId': movie_id,'links': details['links'] if details else {},'similarity': 1 - best_dist})
        
        return recommendations[:n]


    # Recommend with Collaborative iterm filtering 
    def recommend_collaborative(self, title, n=5):
        
        movie_id = self.title_to_id.get(title)
        movie_code = self.reverse_movies.get(movie_id)
        target_vector = self.collab_matrix[movie_code].reshape(1, -1)
        distances, indices = self.collab_knn.kneighbors(target_vector, n_neighbors=n+1)
        similar_users = indices[0][1:]
        similar_distances = distances[0][1:]
        recommendations = []    
        for i, movies in enumerate(similar_users):
            movie_id_from_code = self.movie_mapping[movies]
            similar_title = self.id_to_title.get(movie_id_from_code)
            if similar_title:
                details = self.get_movie_details(similar_title)
            recommendations.append({'title': similar_title,'movieId': movie_id_from_code,'links': details['links'] if details else {},'similarity': 1 - similar_distances[i]})
        return recommendations

    def recommend_all(self, title, n=5):
        return {'tfidf': self.recommend_tfidf(title,n), 'cluster':self.recommend_cluster(title,n),'collaborative':self.recommend_collaborative(title,n)}

def main(name):
    recommender = MovieRecommender()
    exists, maches = recommender.check_movie(name)
    if not exists:
        return
    results = recommender.recommend_all(name)
    
    print('=' * 60)
    print("Base on TF-IDF:")
    print("=" * 60)
    for i, movie in enumerate(results['tfidf'], 1):
        print(f"{i}. {movie['title']} (similarity: {movie['similarity']:.3f})")
    
    print("\n" + "=" * 60)
    print("Base on TF-IDF + KMeans:")
    print("=" * 60)
    for i, movie in enumerate(results['cluster'], 1):
        print(f"{i}. {movie['title']} (similarity: {movie['similarity']:.3f})")
    
    print("\n" + "=" * 60)
    print("Base on collaborative filtering:")
    print("=" * 60)
    for i, movie in enumerate(results['collaborative'], 1):
        print(f"{i}. {movie['title']} (similarity: {movie['similarity']:.3f})")

if __name__ =='__main__':
    name = input('Input a movie name:')
    main(name)