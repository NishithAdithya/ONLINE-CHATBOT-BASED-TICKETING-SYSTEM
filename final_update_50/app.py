# Importing essential libraries and modules
from flask import Flask, render_template, request, redirect, url_for, jsonify
from markupsafe import Markup
import numpy as np
import pandas as pd
import csv
import requests 
import config
import pickle
import io
import os
import random
import string
from PIL import Image 
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from chat import get_response
from translate import Translator
import joblib
import pymysql
pymysql.install_as_MySQLdb()
import MySQLdb
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix

# Initialize lists
gmail_list = []
password_list = []
gmail_list1 = []
password_list1 = []

# Generate random session identifier
random_alphabets = ''.join(random.choices(string.ascii_uppercase, k=3))
random_integers = ''.join(random.choices(string.digits, k=3))
random_combination = random_alphabets + random_integers

print(random_combination)



app = Flask(__name__)

# Simple in-memory cache for translations to reduce repeated API calls
translations_cache = {}

# render home page

# Function to initialize or load chat history
def load_chat_history():
    chat_history = []
    file_path = 'chat_history.csv'

    if os.path.exists(file_path):
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            for row in reader:
                # row format: random_combination, user_message, bot_response
                if len(row) >= 3:
                    # If translations were saved they will be in columns 3..6 (kn,hi,ta,ml)
                    translations = {
                        'en': row[2]
                    }
                    if len(row) >= 7:
                        translations['kn'] = row[3]
                        translations['hi'] = row[4]
                        translations['ta'] = row[5]
                        translations['ml'] = row[6]
                    else:
                        translations['kn'] = translations['hi'] = translations['ta'] = translations['ml'] = row[2]

                    chat_history.append({'random_combination': row[0], 'user_message': row[1], 'bot_response': row[2], 'translations': translations})

    return chat_history

def load_chat_history2(target_combination):
    chat_history = []
    file_path = 'chat_history.csv'

    if os.path.exists(file_path):
        with open(file_path, 'r', newline='', encoding='utf-8') as file:
            reader = csv.reader(file)
            for row in reader:
                # Assuming the 'random_combination' field is in the second column (index 1)
                if len(row) >= 3 and row[0] == target_combination:
                    translations = {'en': row[2]}
                    if len(row) >= 7:
                        translations['kn'] = row[3]
                        translations['hi'] = row[4]
                        translations['ta'] = row[5]
                        translations['ml'] = row[6]
                    else:
                        translations['kn'] = translations['hi'] = translations['ta'] = translations['ml'] = row[2]

                    chat_history.append({'random_combination': row[0], 'user_message': row[1], 'bot_response': row[2], 'translations': translations})

    return chat_history

# Function to save a new message to the chat history
def save_to_chat_history(random_combination, user_message, bot_response, translations=None):
    """Save a chat row. translations is a dict with keys 'kn','hi','ta','ml' (optional).
    If translations is None, we'll write only the basic columns so older rows remain compatible."""
    file_path = 'chat_history.csv'

    with open(file_path, 'a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        if translations and all(k in translations for k in ('kn','hi','ta','ml')):
            writer.writerow([random_combination, user_message, bot_response, translations['kn'], translations['hi'], translations['ta'], translations['ml']])
        else:
            writer.writerow([random_combination, user_message, bot_response])
#@ app.route('/')
#def home():
#    title = 'Coalbot'
#    return render_template('index4.html', title=title)

# render crop recommendation form page
@app.route('/')
def home():
    return render_template('index5.html') 






@app.route('/logedin33',methods=['POST','GET']) 
def logedin33():
    # When a user logs in / enters chat, clear existing chat history so reload shows empty chat
    file_path = 'chat_history.csv'
    try:
        # remove the file if exists to clear history
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Could not clear chat history: {e}")

    return render_template('login44.html') 









@app.route('/logedin',methods=['POST'])
def logedin():
    int_features3 = [str(x) for x in request.form.values()]
    print(int_features3)
    logu=int_features3[0]
    passw=int_features3[1]
    # Clear chat history file so the chat starts fresh for this session
    file_path = 'chat_history.csv'
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Could not clear chat history on /logedin: {e}")
    return render_template('chatbot.html', chat_history=load_chat_history2(random_combination))

@app.route('/chat', methods=['POST'])
def chat():
    if request.method == 'POST':
        message = request.json.get('message') or request.form.get('message')
        if message:
            # Get response using your chat.py get_response function
            bot_response = get_response(message)
            
            # Always return JSON for AJAX/fetch calls
            return jsonify({
                'response': str(bot_response),
                'type': 'text'
            })

@app.route('/translate', methods=['POST'])
def translate():
    """Translate text to a target language"""
    try:
        data = request.json
        text = data.get('text', '')
        target_language = data.get('language', 'en')
        
        if not text or target_language == 'en':
            return jsonify({'translated_text': text})
        
        # Use translate library for translation
        translator = Translator(to_lang=target_language)
        translated_text = translator.translate(text)
        
        return jsonify({
            'translated_text': translated_text,
            'original_text': text,
            'language': target_language
        })
    except Exception as e:
        print(f"Translation error: {e}")
        # Return original text if translation fails
        return jsonify({
            'translated_text': data.get('text', ''),
            'error': str(e)
        })
        
@app.route('/register_page')
def register_page():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    # Get form data directly using request.form
    user_id = request.form.get('user_id', '')
    password = request.form.get('password', '')
    
    # Add the user to your lists (you might want to use a database instead)
    gmail_list.append(user_id)
    password_list.append(password)
    
    # Redirect to login page after successful registration
    return redirect(url_for('logedin33'))
    r1=int_features2[0]
    print(r1)
    
    r2=int_features2[1]
    print(r2)
    logu1=int_features2[0]
    passw1=int_features2[1]
        
    

    

   # if int_features2[0]==12345 and int_features2[1]==12345:

   
    
                 # return jsonify({'result':'succesfully registered'})
    return render_template('login44.html')

                      



@app.route('/chatboat', methods=['GET', 'POST'])
def chatboat():
   
    return render_template('login44.html')


@app.route('/ask', methods=['POST'])
def ask():
    user_message = request.form['user_message']
    return redirect(url_for('chat'), code=307)  # 307 to preserve POST method


@app.route('/payment', methods=['GET', 'POST'])
def payment():
    # Handle payment submission (simulated) and finalize booking
    if request.method == 'POST':
        total = request.form.get('total')
        summary = request.form.get('summary')
        upi = request.form.get('upi')
        email = request.form.get('email')
        payment_method = request.form.get('payment_method', 'upi')
        price_breakdown = request.form.get('price_breakdown', '{}')

        # Save booking to CSV (minimal fields)
        try:
            from chat import save_to_csv
            otp = random.randint(100000, 999999)
            payment_status = 'Success'
            save_to_csv(["N/A", "N/A", summary, summary, total, upi, otp, payment_status])
        except Exception as e:
            print('Error saving booking:', e)

        # Attempt to send email if configured
        try:
            import smtplib
            from email.message import EmailMessage
            if hasattr(config, 'SMTP_SERVER'):
                msg = EmailMessage()
                msg['Subject'] = 'Your tickets from Quick Chat'
                msg['From'] = getattr(config, 'SMTP_FROM', 'noreply@example.com')
                msg['To'] = email
                email_body = f"""
Thank you for booking with us!

Booking Summary: {summary}
Total Amount: ₹{total}
Payment Method: {payment_method.upper()}
Payment Status: Confirmed

Your tickets will be ready at the museum.
Thank you!
                """
                msg.set_content(email_body)
                with smtplib.SMTP(config.SMTP_SERVER, getattr(config, 'SMTP_PORT', 25)) as s:
                    if getattr(config, 'SMTP_STARTTLS', False):
                        s.starttls()
                    if getattr(config, 'SMTP_USER', None):
                        s.login(config.SMTP_USER, config.SMTP_PASS)
                    s.send_message(msg)
        except Exception as e:
            print('Email send failed (check config):', e)

        return render_template('payment.html', total=total, summary=summary, success=True, price_breakdown=price_breakdown)

    # GET: show payment form
    total = request.args.get('total') or ''
    summary = request.args.get('summary') or ''
    price_breakdown_json = request.args.get('price_breakdown') or '{}'
    
    # Parse and format price breakdown for display
    try:
        import json
        price_breakdown_dict = json.loads(price_breakdown_json)
        # Convert dict to proper format for template: {type: (qty, unit_price, total)}
        formatted_breakdown = {k: tuple(v) for k, v in price_breakdown_dict.items()}
    except:
        formatted_breakdown = {}
    
    return render_template('payment.html', total=total, summary=summary, price_breakdown=formatted_breakdown, price_breakdown_json=price_breakdown_json)





# ===============================================================================================
if __name__ == '__main__':
    app.run(debug=True)
