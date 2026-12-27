# Musician’s Practice Hub
#### Video Demo:  <https://youtu.be/rjkjOSDsRfs>
#### Description:
Musician’s Practice Hub is a web application that gathers all musicians' practice needs in one place.  
It features a metronome, tuner, a practice log, and a dashboard for tracking progress.  
The app is designed to help musicians of all levels improve their skills by providing essential tools and resources in a user-friendly interface.

I chose to build this project because in my experience as a musician, I couldn't find a single app that combined all the tools I needed for effective practice, and even the separate tools often had essential features behind paywalls.  
So, I wanted to provide a solution for musicians to have access to all the tools they need in one place, free of charge.

This project was built using Flask, HTML, CSS, JavaScript, SQLite, and Bootstrap.

### Features:
The website includes:  
- A login/register system with hashed passwords stored in a database, so you can see your personalized practice data.  
- A dashboard that displays a quick overview of everything: a practice calendar, your practice statistics, recent sessions, and streak.  
- A metronome with adjustable tempo, subdivisions, and time signatures. It also has a tempo trainer option in which muted/played bars can be chosen to train the internal clock.  
- A tuner that supports various instruments and allows for custom tuning.  
- A practice log to record practice sessions with the date, duration, instrument, etc. It can be used to set goals and track progress over time.  

### Screenshots

**Dashboard**

![Dashboard](screenshots/dashboard.png)

**Metronome**

![Metronome](screenshots/metronome.png)

**Tuner**

![Tuner](screenshots/tuner.png)

**Practice Log**

![Practice Log](screenshots/practicelog.png)
### How to Run
To run the project locally, first clone the repository and navigate to the project folder:

```bash
git clone YOUR_REPOSITORY_URL
cd StudyWorkspace
```

Create and activate a virtual environment:

**Windows:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

### Files
- **app.py** — This is the main Flask application file. It serves as the entry point for the webpage. It sets up the Flask app, configures the session handling, ensures pages aren’t cached so users always see updated data, and contains the routes for all the webpages.  
  - `/` — the dashboard, which displays the logged-in user’s streak, weekly statistics, and calendar of practice sessions.  
  - `/login` and `/register` — handle authentication with username/password, storing passwords securely with hashing in a database.  
  - `/logout` — clears the session which effectively logs out the user.  
  - `/metronome` and `/tuner` — render the respective tools’ pages.  
  - `/practicelog` — allows users to add new practice sessions (with instrument, duration, date, notes, and goals) and view their history. The data is added to a database after proper error checking for later use.  

- **practicehub.db** — SQLite database file for storing user data and practice logs. Contains two tables:  
  - `users` — stores user information including username and hashed password.  
  - `practice_log` — records practice sessions with fields for user ID, date, duration, instrument, notes, and goals.  

- **templates/** — Contains the HTML files used for the website:  
  - **register.html** — Defines the user registration page. Checks for existing usernames and ensures password confirmation matches.  
  - **login.html** — Defines the user login page. Checks the username and if the password hash matches the stored hash for authentication.  
  - **index.html** — Defines the main entry page with navigation. Displays statistics for this week along with a streak counter. It also shows a calendar view of practice sessions highlighting the instruments practiced and for how many minutes.  
  - **metronome.html** — Defines the metronome page. Lets users set tempo, time signature, and subdivisions. Includes a tempo trainer that mutes selected bars. JavaScript handles beat interval calculation and generates the click sounds.  
  - **tuner.html** — Defines the tuner page. Uses the Web Audio API to access the microphone and analyze audio input. It analyzes the audio using autocorrelation to determine the frequency and maps it to the closest musical note. It displays the detected note and has a bar that shows how flat or sharp it is.  
  - **practicelog.html** — Defines the practice log page for recording sessions. Has a form for entering instrument, date, duration, and optionally notes and goals. It has a button that displays a history of past sessions in a table format.  
  - **layout.html** — Defines the shared page layout.  
  - **apology.html** — Defines the error message page.  

- **static/** — Contains the static files used by the website, including the CSS stylesheet and JavaScript files.  

- **helpers.py** — Defines utility functions for database operations and user authentication. Functions include:  
  - `login_required` — Decorator to ensure routes are only accessible to logged-in users.  
  - `apology` — Renders an error message template with a given message and HTTP status code.  
  - `query_db` — Executes SQL queries against the SQLite database and returns results.  

### Design Choices and Challenges
- One of first challenges I faced was with the metronome. I chose to implement the metronome manually in JavaScript instead of using an API to keep the project lightweight.
I used JavaScript's timing functions to build the metronome. The issue arose when i added the accent first beat feature. Manually restarting the audio clip everytime
caused a tiny pause between the clicks. Upon further inspection, I realized that the same issue occurs at certain tempos.
To solve this, I had to carefully reset the audio’s playback position and manage two different click sounds without messing with the rhythm.
This gave me a much deeper understanding of how browsers handle audio playback and the millisecond accuracy required.

- The tuner presented a frustrating set of challenges initially. I started by using a pre-built JavaScript tuning library. It wouldn't integrate properly with my project no matter what i tried.
So, I decided to build the tuner from scratch using the Web Audio API. The biggest challenge was accurately detecting pitch in real-time. I had some help with all the functions required to analyze the frequencies and match them to the closest musical note.
This deepened my understanding of digital signal processing and learned how complex and interesting audio analysis can be.


### Future Improvements
- Add more instruments and custom tuning options to the tuner.
- Implement a dark mode for better usability in low-light environments.
- Add social features like sharing practice logs or competing in challenges with friends.
- Switch the meteronome to use the Web Audio API for even more precise timing and sound generation.
- Add a page for creating your own sheet music or tabs.
- Add a teacher mode where a teacher can track multiple students' progress.
- Add sound packs for the metronome
- Add a setlist feature for the metronome and tuner.


### Acknowledgements
Parts of this project were developed with the help of AI for debugging, syntax, and help with certain tricky functions.  
All final implementation decisions and code is my own.