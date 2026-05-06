const BASE_URL = "http://localhost:8000";

const form = document.getElementById("applicationForm");
const messageDiv = document.getElementById("message");

// Check login
window.addEventListener("DOMContentLoaded", () => {
    const applicantId = localStorage.getItem("user_id");

    if (!applicantId) {
        messageDiv.innerText = "⚠️ Please login first.";
        form.style.display = "none";

        setTimeout(() => {
            window.location.href = "login.html";
        }, 2000);
    }
});

document.getElementById("applicantName").innerText =
    "Applicant: " + localStorage.getItem("name");
// Submit application
form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const applicantId = localStorage.getItem("user_id");

    const data = {
        applicant_id: parseInt(applicantId),
        housing_type: document.getElementById("housing_type").value,
        monthly_income: parseFloat(document.getElementById("monthly_income").value),
        family_size: parseInt(document.getElementById("family_size").value)
    };

    try {
        const response = await fetch(`${BASE_URL}/applications/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)   // ✅ THIS IS THE FIX
        });

        const result = await response.json();

        if (response.ok) {
            messageDiv.style.display = "block";
            messageDiv.classList.remove("error");
            messageDiv.classList.add("success");

            messageDiv.innerText = "✅ Application submitted successfully!";
            setTimeout(() => {
            form.reset();

            }, 1500);
        } else {
            messageDiv.className = "message error";
            messageDiv.innerText = result.detail || "❌ Failed to apply";
        }

    } catch (error) {
        console.error(error);
        messageDiv.innerText = "❌ Server error";
    }
});