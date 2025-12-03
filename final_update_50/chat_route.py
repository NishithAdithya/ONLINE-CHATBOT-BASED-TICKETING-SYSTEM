# Add this route with your existing imports and routes
@app.route('/chat', methods=['POST'])
def chat():
    if request.method == 'POST':
        message = request.form.get('message')
        if message:
            # Get response using your chat.py get_response function
            response = get_response(message)
            # Save to chat history
            save_to_chat_history(random_combination, message, response)
            return render_template('chatbot.html', 
                                user_message=message,
                                bot_response=response,
                                chat_history=load_chat_history2(random_combination))