import requests
base = 'http://127.0.0.1:5000'
# clear by hitting logedin33
r = requests.get(base + '/logedin33')
print('GET /logedin33', r.status_code)
# simulate login POST to /logedin with form fields
r = requests.post(base + '/logedin', data={'username':'test','password':'test'})
print('POST /logedin', r.status_code)
# send a chat message
r = requests.post(base + '/chat', data={'message':'hello'} )
print('POST /chat', r.status_code)
print(r.text[:800])
