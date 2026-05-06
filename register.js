const BASE_URL = "http://127.0.0.1:8000";

document.getElementById("applicantForm").addEventListener("submit", async function(e) {
    e.preventDefault();

    const data = {
        first_name: document.getElementById("first_name").value,
        last_name: document.getElementById("last_name").value,
        national_id: document.getElementById("national_id").value,
        email: document.getElementById("email").value,
        phone_number: document.getElementById("phone_number").value,
        gender: document.getElementById("gender").value,
        county: document.getElementById("county").value,
        date_of_birth: document.getElementById("date_of_birth").value,
        password: document.getElementById("password").value,

        // ✅ FIXED
        is_disabled: document.getElementById("is_disabled").ariaChecked,
        is_single_parent: document.getElementById("is_single_parent").checked
    };

    console.log("Sending to:", `${BASE_URL}/applicants/`);

    try {
        const response = await fetch(`${BASE_URL}/applicants/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();
        console.log(result);

       if (response.ok) {
          document.getElementById("message").innerText = "✅ Registration successful!";
          document.getElementById("applicantForm").reset(); // clear form
          } else {
        document.getElementById("message").innerText = "❌ Error: " + result.detail;
          }

    } catch (error) {
        console.error(error);
        document.getElementById("message").innerText = "❌ Cannot connect to backend";
    }
});