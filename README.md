# Superheroes API

A simple Flask API for managing superheroes and their powers. Built as part of a web development project.

## Author
Esther

## What it does
This API lets you:
- View all superheroes in the database
- Get detailed info about a specific hero including their powers
- Browse available superpowers
- Update power descriptions
- Create new relationships between heroes and powers

## Getting started

First, make sure you have Python installed. Then:

1. Install the required packages:
   ```bash
   pip install -r requirements.txt
   

2. If you want email notifications (optional), set these up:
   ```bash
   export MAIL_USERNAME=your_email@gmail.com
   export MAIL_PASSWORD=your_password
   ```

3. Set up the database with some sample data:
   ```bash
   python seed.py
   ```

4. Start the server:
   ```bash
   python app.py
   ```

The API will be running at `http://localhost:5000`

## How to use it

### Get all heroes
`GET /heroes`

Returns a list of all heroes with their basic info.

### Get a specific hero
`GET /heroes/1`

Returns detailed info about hero with ID 1, including all their powers.

### Get all powers
`GET /powers`

Returns a list of all available superpowers.

### Get a specific power
`GET /powers/1`

Returns info about power with ID 1.

### Update a power description
`PATCH /powers/1`

Send JSON with new description:
```json
{
  "description": "Your new description here (must be at least 20 characters)"
}
```

### Give a hero a new power
`POST /hero_powers`

Send JSON to create a new hero-power relationship:
```json
{
  "strength": "Strong",
  "hero_id": 1,
  "power_id": 2
}
```

## Rules
- Power descriptions must be at least 20 characters long
- Strength levels can only be "Strong", "Weak", or "Average"
- Heroes and powers must exist before you can link them

## Troubleshooting

If you run into issues:
- Make sure Python 3.6+ is installed
- Check that all dependencies installed correctly
- The database file gets created automatically when you run seed.py
- Email features are optional - the API works fine without them

## What's included

The database comes pre-loaded with 10 heroes and 4 powers to get you started:
- Heroes like Ms. Marvel, Spider-Gwen, and Captain Marvel
- Powers like super strength, flight, and elasticity

Feel free to add your own!

## Tech stack
- Flask for the web framework
- SQLAlchemy for database stuff
- SQLite for storing data
- Flask-Mail for sending emails when new powers are added

## Notes

This was built as a learning project to practice Flask APIs and database relationships. The code is kept simple and straightforward - perfect for understanding how REST APIs work!