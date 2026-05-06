const BASE_URL = "http://localhost:8000";
const form = document.getElementById("loginForm");

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const data = {
        email: document.getElementById("email").value,
        password: document.getElementById("password").value
    };

    try {
        const response = await fetch(`${BASE_URL}/login/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (response.ok) {
            // ✅ SAVE TOKEN (MOST IMPORTANT)
            localStorage.setItem("token", result.access_token);
            localStorage.setItem("token", result.token);  
            localStorage.setItem("role", result.role);

            // ✅ Save user info
            localStorage.setItem("user_id", result.user_id);
            localStorage.setItem("name", result.name);
            localStorage.setItem("role", result.role); // if backend returns role

            document.getElementById("message").innerText = "Login successful";

            // 🔥 Redirect based on role
            if (result.role === "admin") {
                window.location.href = "Admin-dashboard.html";
            } else {
                window.location.href = "homepage.html";
            }

        } else {
            document.getElementById("message").innerText = result.detail;
        }

    } catch (error) {
        console.error(error);
        document.getElementById("message").innerText = "Server error";
    }
});