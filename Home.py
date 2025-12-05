import streamlit as st
import pandas as pd
import re 
import time
import altair as alt

st.set_page_config(
    page_title="Cinema Platform Demo Home",
    layout="wide",
    initial_sidebar_state="expanded"
)

SHOWTIMES = {
    'Room 1 (14:00)': 14.00,
    'Room 2 (17:30)': 17.30,
    'Room 3 (21:00)': 21.00
}

ORIGINAL_MOVIE_METADATA = {
    "Contact (1997)": {"genre": "Sci-Fi", "emoji": "🚀", "price": 12.5},
    "Star Wars (1977)": {"genre": "Sci-Fi", "emoji": "🚀", "price": 12.5},
    "Fargo (1996)": {"genre": "Drama", "emoji": "🎭", "price": 12.5},
    "Air Force One (1997)": {"genre": "Action", "emoji": "💥", "price": 12.5},
    "Liar Liar (1997)": {"genre": "Comedy", "emoji": "😂", "price": 12.5},
    "Titanic (1997)": {"genre": "Drama", "emoji": "🚢", "price": 12.5},
    "English Patient, The (1996)": {"genre": "Drama", "emoji": "🎭", "price": 12.5},
    "Twister (1996)": {"genre": "Action", "emoji": "🌪️", "price": 12.5},
    "Independence Day (ID4) (1996)": {"genre": "Sci-Fi", "emoji": "👽", "price": 12.5},
    "Scream (1996)": {"genre": "Thriller", "emoji": "🔪", "price": 12.5},
    "Rock, The (1996)": {"genre": "Action", "emoji": "💥", "price": 12.5},
    "Jerry Maguire (1996)": {"genre": "Comedy", "emoji": "😂", "price": 12.5},
    "Mission: Impossible (1996)": {"genre": "Action", "emoji": "🕶️", "price": 12.5},
    "Fugitive, The (1993)": {"genre": "Thriller", "emoji": "🏃", "price": 12.5},
    "Godfather, The (1972)": {"genre": "Drama", "emoji": "🍝", "price": 12.5},
    "Silence of the Lambs, The (1991)": {"genre": "Thriller", "emoji": "🐑", "price": 12.5},
    "Men in Black (1997)": {"genre": "Sci-Fi", "emoji": "🕶️", "price": 12.5},
    "Shawshank Redemption, The (1994)": {"genre": "Drama", "emoji": "⛓️", "price": 12.5},
    "Toy Story (1995)": {"genre": "Comedy", "emoji": "🤠", "price": 12.5},
    "Forrest Gump (1994)": {"genre": "Drama", "emoji": "🏃", "price": 12.5},
    "Willy Wonka and the Chocolate Factory (1971)": {"genre": "Comedy", "emoji": "🍫", "price": 12.5},
    "Apollo 13 (1995)": {"genre": "Sci-Fi", "emoji": "🌕", "price": 12.5},
    "Terminator 2: Judgment Day (1991)": {"genre": "Action", "emoji": "🤖", "price": 12.5},
    "Beautiful Mind, A (2001)": {"genre": "Drama", "emoji": "🧠", "price": 12.5},
    "Sixth Sense, The (1999)": {"genre": "Thriller", "emoji": "👻", "price": 12.5},
    "Good Will Hunting (1997)": {"genre": "Drama", "emoji": "🧠", "price": 12.5},
    "Pulp Fiction (1994)": {"genre": "Thriller", "emoji": "🍔", "price": 12.5},
    "Braveheart (1995)": {"genre": "Action", "emoji": "🗡️", "price": 12.5}
}

BASE_METADATA_FALLBACK = {
    "genre": "Unknown", 
    "emoji": "🎬", 
    "price": 12.5
}


def standardize_film_name(name):
    if not name:
        return ""
    
    name = name.strip()
    name = name.strip('\'"').strip()
    
    if name and re.match(r'.*\s\(\d{4}[^\)]*$', name):
        if not name.endswith(')'):
            name += ')'
            
    name = name.strip('\'") ')
    name = re.sub(r'[\r\n,.]\s*$', '', name) 

    return name.strip()


@st.cache_data
def load_data(file_path):
    
    try:
        df = pd.read_csv("/Users/tahrizineeddine/Downloads/movie_association_rules.csv") 
    except FileNotFoundError:
        st.error(f"Erreur: Le fichier 'movie_association_rules.csv' n'a pas été trouvé. Assurez-vous qu'il se trouve dans le répertoire racine du projet ou que le chemin d'accès est correct.")
        st.stop()

    def clean_frozenset(text):
        if isinstance(text, str):
            items = text.strip("frozenset({'\"").strip("'})\"").replace("', '", ",").replace('","', ",").replace(" & ", ",").split(",")
            
            cleaned_items = [standardize_film_name(item) for item in items if standardize_film_name(item)]
            
            return " & ".join(sorted(cleaned_items))
        return text

    df['antecedents'] = df['antecedents'].apply(clean_frozenset)
    df['consequents'] = df['consequents'].apply(clean_frozenset)
    
    all_movies_from_rules = set()
    for col in ['antecedents', 'consequents']:
        for rule_set in df[col].unique():
            if rule_set:
                for movie in rule_set.split(' & '):
                    movie_name = movie.strip()
                    if movie_name:
                        all_movies_from_rules.add(movie_name)
            
    hybrid_metadata = {}
    for movie in all_movies_from_rules:
        if movie in ORIGINAL_MOVIE_METADATA:
            hybrid_metadata[movie] = ORIGINAL_MOVIE_METADATA[movie]
        else:
            hybrid_metadata[movie] = BASE_METADATA_FALLBACK.copy()
    
    st.session_state['movie_list'] = sorted(list(hybrid_metadata.keys()))
    st.session_state['movie_metadata'] = hybrid_metadata
    
    st.session_state['all_genres'] = sorted(list(set(data['genre'] for data in hybrid_metadata.values())))
    
    st.session_state['df_rules'] = df.rename(columns={
        'antecedents': 'Primary Film(s)', 
        'consequents': 'Recommended Film(s)',
        'confidence': 'Confidence',
        'lift': 'Lift'
    })
    
    if 'app_state' not in st.session_state:
        st.session_state['app_state'] = 'catalog'
    
    if 'selected_films_to_reserve' not in st.session_state:
        st.session_state['selected_films_to_reserve'] = []
    
    if 'catalog_selections' not in st.session_state:
        st.session_state['catalog_selections'] = {}

    return df

load_data("movie_association_rules.csv")

def go_to_catalogue():
    st.session_state['app_state'] = 'catalog'
    st.session_state['selected_films_to_reserve'] = []
    st.session_state['catalog_selections'] = {}
    st.rerun()

def show_catalog():
    
    st.title("🍿 Welcome to the Cinema Platform Demo")
    st.markdown("---")
    st.header("Available Films (The Catalogue)")

    st.sidebar.header("Filter Films")
    
    search_term = st.sidebar.text_input("Search Film Title:", placeholder="e.g., Star Wars").strip()

    filtered_movies = st.session_state.get('movie_list', [])
    
    if search_term:
        search_regex = re.compile(re.escape(search_term), re.IGNORECASE)
        filtered_movies = [
            movie for movie in filtered_movies
            if search_regex.search(movie)
        ]

    st.subheader(f"Displaying {len(filtered_movies)} films")
    
    cols_per_row = 3
    cols = st.columns(cols_per_row)
    
    if 'catalog_selections' not in st.session_state:
        st.session_state['catalog_selections'] = {}

    for i, movie in enumerate(filtered_movies):
        col = cols[i % cols_per_row]
        metadata = st.session_state['movie_metadata'].get(movie, {'genre': 'N/A', 'emoji': '❓', 'price': 0.0})
        
        with col:
            st.markdown(f"## {metadata['emoji']} {movie}")
            
            st.write(f"**Price:** $ {metadata['price']:.2f}")
            
            is_selected = col.checkbox("Select Film", 
                key=f"chk_{movie}", 
                value=st.session_state['catalog_selections'].get(movie, False)
            )
            
            if is_selected:
                st.session_state['catalog_selections'][movie] = True
            elif movie in st.session_state['catalog_selections'] and not is_selected:
                del st.session_state['catalog_selections'][movie]
                
            st.markdown("---")

    if not filtered_movies:
        st.warning("No films match your current filters.")

    final_selections = sorted(list(st.session_state['catalog_selections'].keys()))
    
    st.sidebar.markdown("---")
    
    if final_selections:
        st.sidebar.success(f"{len(final_selections)} film(s) selected: {', '.join(final_selections)}")
        if st.sidebar.button("Proceed to Reservation"):
            st.session_state['selected_films_to_reserve'] = final_selections
            st.session_state['app_state'] = 'reservation'
            st.rerun()
    else:
        st.sidebar.info("Select at least one film to reserve.")


def show_reservation_form():
    
    if st.button("⬅️ Back to Catalogue"):
        go_to_catalogue()

    selected_films = st.session_state['selected_films_to_reserve']
    df_rules = st.session_state['df_rules'] 
    
    st.title("🎟️ Reservation Form")
    st.markdown("---")
    
    st.header("1. Your Current Selections")
    
    if not selected_films:
        st.warning("Your reservation list is empty. Please select films from the catalogue.")
        if st.button("Go to Catalogue", key="empty_reservation_list"):
            go_to_catalogue()
        return 

    for i, film in enumerate(selected_films):
        metadata = st.session_state['movie_metadata'].get(film, BASE_METADATA_FALLBACK)
        col_name, col_price, col_remove = st.columns([6, 1, 1])
        
        with col_name:
            st.markdown(f"**{metadata['emoji']} {film}**")
        with col_price:
            st.write(f"${metadata['price']:.2f}")
        with col_remove:
            if st.button("❌ Remove", key=f"remove_btn_{i}"):
                film_to_remove = st.session_state['selected_films_to_reserve'].pop(i)
                if film_to_remove in st.session_state['catalog_selections']:
                    del st.session_state['catalog_selections'][film_to_remove]
                st.rerun() 

    st.markdown("---")
    
    total_base_price = sum(
        st.session_state['movie_metadata'].get(film, {}).get('price', 12.50)
        for film in st.session_state['selected_films_to_reserve']
    )
    
    df_recommendations = df_rules[
        df_rules['Primary Film(s)'].apply(lambda x: any(f in x for f in selected_films))
    ].copy()

    df_recommendations = df_recommendations[
        (df_recommendations['Confidence'] >= 0.4) & 
        (df_recommendations['Lift'] >= 1.25) 
    ]
    df_recommendations = df_recommendations.sort_values(['Lift', 'Confidence'], ascending=False)
    
    
    if not df_recommendations.empty:
        st.subheader("2. ✨ Film Recommendations Based on Your Choices")
        st.write("We noticed a strong viewing pattern for these films. Would you like to add one to your booking?")

        unique_recommendations = {} 
        
        for _, row in df_recommendations.iterrows():
            recommended_films = [f.strip() for f in row['Recommended Film(s)'].split(' & ')]
            
            for film in recommended_films:
                if film not in unique_recommendations or row['Lift'] > unique_recommendations[film][0]:
                    unique_recommendations[film] = (row['Lift'], row['Confidence'])

        sorted_recommendations = sorted(
            unique_recommendations.items(), 
            key=lambda item: item[1][0], 
            reverse=True
        )

        cols_per_row = 3
        cols = st.columns(cols_per_row)
        
        recommendation_count = 0 

        for i, (film, (lift, confidence)) in enumerate(sorted_recommendations):
            
            if film in selected_films:
                continue
            
            if recommendation_count >= 6:
                break
                
            col = cols[recommendation_count % cols_per_row]
            
            with col:
                metadata = st.session_state['movie_metadata'].get(film, BASE_METADATA_FALLBACK)
                
                with st.container(border=True):
                    st.markdown(f"#### {metadata['emoji']} **{film}**")
                    
                    st.write(f"**Price:** $ {metadata['price']:.2f}")
                    
                    if st.button(f"➕ Add Film", key=f"rec_btn_{film}"):
                        st.session_state['selected_films_to_reserve'].append(film)
                        st.rerun()
                        
            recommendation_count += 1

        if recommendation_count > 0:
            st.markdown("---")
        else:
            st.info("The recommended films are already in your reservation list.")
    
    else:
        st.info("No strong alternative viewing patterns found in our data for your selection.")
    
    with st.form("reservation_form"):
        
        st.subheader("3. Showtime and Tickets (Salons)")
        
        selected_showtime = st.selectbox(
            "Select Showtime and Room ('Salons'):",
            options=list(SHOWTIMES.keys()),
            key="showtime_select"
        )
        
        ticket_quantity = st.number_input(
            "Number of Tickets:",
            min_value=1,
            max_value=10,
            value=1,
            key="ticket_qty"
        )
        
        st.markdown("---")

        st.subheader("4. Your Contact Information (All fields are required)")
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("First Name:", key="first_name_input")
        with col2:
            last_name = st.text_input("Last Name:", key="last_name_input")
            
        email = st.text_input("Email:", key="email_input")
        
        st.markdown("---")
        
        st.subheader("5. Payment Summary")
        
        final_total_base_price = sum(
            st.session_state['movie_metadata'].get(film, {}).get('price', 12.50)
            for film in st.session_state['selected_films_to_reserve']
        )
        total_price = final_total_base_price * ticket_quantity 
        
        st.metric(label="Total Cost:", value=f"$ {total_price:.2f}")
        st.markdown(f"*Price based on {len(st.session_state['selected_films_to_reserve'])} film(s) and {ticket_quantity} ticket(s) total.*")
        
        st.markdown("---")
        
        submitted = st.form_submit_button("Finalize Reservation")

    if submitted:
        if not name or not last_name or not email:
            st.error("Please fill out all required fields.")
        elif not st.session_state['selected_films_to_reserve']:
            st.error("Your reservation list is empty. Please add a film to proceed.")
        else:
            with st.spinner('Processing payment and finalizing reservation...'):
                time.sleep(1.5) 
                
                st.session_state['reservation_name'] = name
                st.session_state['final_booking'] = {
                    'movies': st.session_state['selected_films_to_reserve'],
                    'showtime': selected_showtime,
                    'tickets': ticket_quantity,
                    'total_price': total_price
                }
                
                st.session_state['catalog_selections'] = {
                    film: True for film in st.session_state['selected_films_to_reserve']
                }
                
                st.session_state['app_state'] = 'confirmation' 
                st.rerun()


def show_confirmation_and_recommendations():
        
    final_films = st.session_state.get('final_booking', {}).get('movies', st.session_state['selected_films_to_reserve'])
    reservation_name = st.session_state.get('reservation_name', 'Customer')

    st.title("✅ Reservation Confirmed")
    st.markdown("---")
    
    st.success(f"## Your reservation for **{', '.join(final_films)}** is confirmed!")
    st.markdown(f"Thank you, **{reservation_name}**. Enjoy the show!")
    
    st.markdown("---")

    st.info("Recommendations for alternative films were presented just above the reservation form.")

    st.markdown("---")
    
    if st.button("Go Back to All Films", key="back_to_catalog_bottom"):
        go_to_catalogue()


if st.session_state['app_state'] == 'catalog':
    show_catalog()
    
elif st.session_state['app_state'] == 'reservation':
    show_reservation_form()
    
elif st.session_state['app_state'] == 'confirmation':
    show_confirmation_and_recommendations()