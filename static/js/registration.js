function sendData() {
    let username = document.getElementById('username').value;
    let password = document.getElementById("password").value;
    let email = document.getElementById("email").value;
    let role = document.getElementById("role").value;
    let first_name = document.getElementById("first_name").value;
    let last_name = document.getElementById("last_name").value;
    let date_of_birth = document.getElementById("date_of_birth").value;
    let profile_picture = document.getElementById("profile_picture").files[0];

    let formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    formData.append('email', email);
    formData.append('role', role);
    formData.append('first_name', first_name);
    formData.append('last_name', last_name);
    formData.append('date_of_birth', date_of_birth);
    formData.append('profile_picture', profile_picture);

    fetch('/', {
        method: "POST",
        body: formData
    }).then(response => response.json())
        .then(response => {
            if (response.status === 'ok') {
                console.log('data was send successfully');
            }
        });
}
