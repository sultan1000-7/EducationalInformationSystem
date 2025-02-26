function sendData(){
    let username = document.getElementById('username').value
    let password = document.getElementById("password").value
    let email = document.getElementById("email").value
    let role = document.getElementById("role").value
    let first_name = document.getElementById("first_name").value
    let last_name = document.getElementById("last_name").value
    let date_of_birth = document.getElementById("date_of_birth").value
    let profile_picture = document.getElementById("profile_picture").value

    fetch('/', {
        method: "POST",
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams({
            'username': username,
            'password': password,
            'email': email,
            'role': role,
            'first_name': first_name,
            'last_name': last_name,
            'date_of_birth': date_of_birth,
            'profile_picture': profile_picture
        })
    }).then(response => response.json())
        .then(response => {
            if (response.status === 'ok') {
                console.log('data was send successfully')
            }
        })
}