import dash
from dash import dcc,html,Input,Output,State
from recommend import MovieRecommender

print("loading")
recommender = MovieRecommender()
print("Recommendation Systems is already loaded.")


app = dash.Dash(__name__)

#Deepseek give of UX design
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>Recommendation Systems</title>
        {%favicon%}
        {%css%}
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 40px 20px;
            }
            
            .container {
                max-width: 1400px;
                margin: 0 auto;
            }
            
            .header {
                text-align: center;
                margin-bottom: 40px;
            }
            
            .header h1 {
                font-size: 3rem;
                color: white;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
                letter-spacing: 2px;
            }
            
            .header p {
                color: rgba(255,255,255,0.9);
                margin-top: 10px;
                font-size: 1.1rem;
            }
            
            
            .card {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
                overflow: hidden;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
            }
            
            .card:hover {
                transform: translateY(-5px);
                box-shadow: 0 25px 50px rgba(0,0,0,0.15);
            }
            
            .card-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px 25px;
                font-size: 1.3rem;
                font-weight: 600;
            }
            
            .card-body {
                padding: 25px;
            }
            
            .input-card {
                margin-bottom: 30px;
            }
            
           
            .form-group {
                margin-bottom: 20px;
            }
            
            label {
                display: block;
                margin-bottom: 8px;
                font-weight: 600;
                color: #333;
            }
            
            input, select {
                width: 100%;
                padding: 12px 15px;
                border: 2px solid #e0e0e0;
                border-radius: 10px;
                font-size: 1rem;
                transition: border-color 0.3s;
            }
            
            input:focus, select:focus {
                outline: none;
                border-color: #667eea;
            }
            
            button {
                width: 100%;
                padding: 12px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 1.1rem;
                font-weight: 600;
                cursor: pointer;
                transition: opacity 0.3s;
            }
            
            button:hover {
                opacity: 0.9;
            }
            
            .result-card {
                margin-bottom: 20px;
            }
            
            .movie-card {
                background: #f8f9fa;
                border-radius: 12px;
                padding: 15px;
                margin-bottom: 15px;
                transition: all 0.3s;
                border-left: 4px solid #667eea;
            }
            
            .movie-card:hover {
                background: #e9ecef;
                transform: translateX(5px);
            }
            
            .movie-title {
                font-size: 1.1rem;
                font-weight: 600;
                color: #333;
                margin-bottom: 10px;
            }
            
            .movie-links {
                display: flex;
                gap: 15px;
                margin-top: 10px;
            }
            
            .movie-links a {
                color: #667eea;
                text-decoration: none;
                font-size: 0.9rem;
                padding: 5px 10px;
                background: white;
                border-radius: 20px;
                transition: all 0.3s;
            }
            
            .movie-links a:hover {
                background: #667eea;
                color: white;
            }
            
            .empty-state {
                text-align: center;
                padding: 40px;
                color: #999;
            }
            
            
            .row {
                display: flex;
                gap: 30px;
                flex-wrap: wrap;
            }
            
            .col-4 {
                flex: 0 0 calc(33.333% - 20px);
            }
            
            .col-8 {
                flex: 0 0 calc(66.666% - 10px);
            }
            
            @media (max-width: 768px) {
                .col-4, .col-8 {
                    flex: 0 0 100%;
                }
            }
            
            
            .method-group {
                display: flex;
                gap: 15px;
                flex-wrap: wrap;
                margin-top: 10px;
            }
            
            .method-option {
                flex: 1;
                text-align: center;
            }
            
            .method-option input {
                width: auto;
                margin-right: 8px;
            }
            
            .method-option label {
                display: inline;
                font-weight: normal;
            }
            
            
            input[type="range"] {
                width: 100%;
                padding: 0;
            }
            
            .slider-value {
                text-align: center;
                margin-top: 5px;
                color: #667eea;
                font-weight: 600;
            }
            
            
            .error-message {
                background: #fee;
                border-left: 4px solid #e74c3c;
                padding: 15px;
                border-radius: 10px;
                color: #c0392b;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Creat layout
app.layout = html.Div(className="container", children=[    
    html.Div(className="header", children=[
        html.H1("🎬 Recommendation Systems"),
        html.P("Content filtering| Collaborative iterm filtering | Diversity optimization")
    ]),
    
    
    html.Div(className="row", children=[        
        html.Div(className="col-4", children=[
            html.Div(className="card input-card", children=[
                html.Div(className="card-header", children=["📝 Setting"]),
                html.Div(className="card-body", children=[                    
                    html.Div(className="form-group", children=[
                        html.Label("🎯 Choose a filtering:"),
                        html.Div(className="method-group", children=[
                            html.Label(className="method-option", children=[
                                dcc.RadioItems(
                                    id="method-selector",
                                    options=[
                                        {"label": " Base on content(TF-IDF)", "value": "tfidf"},
                                        {"label": " Base on content and cluster", "value": "cluster"},
                                        {"label": " Base on Collaborative iterm", "value": "collab"}
                                    ],
                                    value="tfidf",
                                    labelStyle={"display": "block", "margin": "10px 0"}
                                )
                            ])
                        ])
                    ]),
                    
                    
                    html.Div(className="form-group", children=[
                        html.Label("🎬 Title of Movie:"),
                        dcc.Dropdown(
                            id="movie-input",
                            placeholder="enter a title of movie ",
                            options=[],
                            value="",
                            clearable=True,
                            style={
                                "width": "100%",
                                "padding": "10px",
                                "border": "2px solid #e0e0e0",
                                "borderRadius": "10px"
                            }
                        )
                    ]),
                    
                    
                    html.Div(className="form-group", children=[
                        html.Label("📊 Number of recommendation:"),
                        dcc.Slider(
                            id="n-slider",
                            min=3,
                            max=10,
                            step=1,
                            value=5,
                            marks={i: str(i) for i in range(3, 11)},
                            tooltip={"placement": "bottom", "always_visible": True}
                        )
                    ]),
                    
                    
                    html.Button("🔍 Start", id="recommend-btn")
                ])
            ])
        ]),
        
        
        html.Div(className="col-8", children=[
            html.Div(id="recommendations-output", children=[
                html.Div(className="card", children=[
                    html.Div(className="card-header", children=["🎯 Result"]),
                    html.Div(className="card-body", children=[
                        html.Div(className="empty-state", children=[
                            "👈 Choose movie and filtering the click 「Start」"
                        ])
                    ])
                ])
            ])
        ])
    ])
])


#   Creat input och output

@app.callback(
    Output("movie-input", "options"),
    Input("movie-input", "search_value")
)
def update_movie_options(search_value):    
    if not search_value:
        return []
    movies = recommender.search_movies(search_value, limit=10)
    return [{"label": m, "value": m} for m in movies]


def create_movie_card(movie, index):   
    links_html = []
    if movie.get('links'):
        if 'imdb' in movie['links']:
            links_html.append(html.A("🎬 IMDb", href=movie['links']['imdb'], target="_blank"))
        if 'tmdb' in movie['links']:
            links_html.append(html.A("🎥 TMDB", href=movie['links']['tmdb'], target="_blank"))
    
    return html.Div(className="movie-card", children=[
        html.Div(className="movie-title", children=[
            f"{index}. {movie['title']}"
        ]),
        html.Div(className="movie-links", children=links_html) if links_html else None
    ])


@app.callback(
    Output("recommendations-output", "children"),
    Input("recommend-btn", "n_clicks"),
    State("movie-input", "value"),
    State("method-selector", "value"),
    State("n-slider", "value")
)
def update_recommendations(n_clicks, movie_title, method, n):    
    if not n_clicks:
        return html.Div(className="card", children=[
            html.Div(className="card-header", children=["🎯 Result"]),
            html.Div(className="card-body", children=[
                html.Div(className="empty-state", children=[
                    "👈 Choose movie and filtering the click 「Start」"
                ])
            ])
        ])
        
    if not movie_title:
        return html.Div(className="card", children=[
            html.Div(className="card-header", children=["🎯 Result"]),
            html.Div(className="card-body", children=[
                html.Div(className="error-message", children=[
                    "⚠️ Enter a title of movie"
                ])
            ])
        ])
    
    
    exists, matches = recommender.check_movie(movie_title)
    if not exists:
        error_content = [html.Div(className="error-message", children=[
            f"❌ No found: {movie_title}"
        ])]
        if matches:
            error_content.append(html.Div(style={"marginTop": "15px"}, children=[
                html.Div("Did you mean:", style={"fontWeight": "600", "marginBottom": "10px"}),
                html.Div([html.Div(m, style={"padding": "5px 0"}) for m in matches])
            ]))
        
        return html.Div(className="card", children=[
            html.Div(className="card-header", children=["🎯 Result"]),
            html.Div(className="card-body", children=error_content)
        ])
        
    method_names = {
        'tfidf': 'Base on content(TF-IDF)',
        'cluster': 'Base on content and cluster',
        'collab': 'Base on Collaborative iterm'
    }
    
    if method == 'tfidf':
        recommendations = recommender.recommend_tfidf(movie_title, n)
    elif method == 'cluster':
        recommendations = recommender.recommend_cluster(movie_title, n)
    else:  
        recommendations = recommender.recommend_collaborative(movie_title, n)
    
    
    movie_cards = []
    for i, movie in enumerate(recommendations, 1):
        movie_cards.append(create_movie_card(movie, i))
    
    movie_cards.append(html.Hr())
    movie_cards.append(html.Div(
        f"Maybe you like",
        style={"textAlign": "center", "color": "#666", "marginTop": "10px"}
    ))
    
    return html.Div(className="card", children=[
        html.Div(className="card-header", children=[
            f"🎯 {method_names[method]}",
            html.Span(f" | Enter: {movie_title}", 
                      style={"fontSize": "0.9rem", "fontWeight": "normal", "marginLeft": "10px"})
        ]),
        html.Div(className="card-body", children=movie_cards)
    ])



if __name__ == '__main__':
    app.run(debug=True, port=8030)