const BASE_URL = "http://localhost:8000";

// 🔐 AUTH
const token = localStorage.getItem("token");
const role = localStorage.getItem("role");

if (!token) {
    alert("Please login first");
    window.location.href = "login.html";
}

if (role !== "admin") {
    alert("Admins only");
    window.location.href = "login.html";
}

// 📥 LOAD DATA
async function loadApplications() {
    try {
        const response = await fetch(`${BASE_URL}/admin/applications`, {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        const data = await response.json();

        if (!response.ok) throw new Error(data.detail);

        displayApplications(data);

    } catch (error) {
        console.error(error);
    }
}

// 📊 DISPLAY
function displayApplications(applications) {
    const table = document.getElementById("applicationsTable");
    table.innerHTML = "";

    applications.forEach(app => {
        table.innerHTML += `
        <tr>
            <td>${app.application_id}</td>
            <td>${app.applicant_id}</td>
            <td>${app.housing_type}</td>
            <td>${app.monthly_income}</td>
            <td>
                <span class="badge ${getStatusClass(app.status)}">
                    ${app.status}
                </span>
            </td>
            <td>
                <button onclick="updateStatus(${app.application_id}, 'Approved')" class="btn btn-success btn-sm">Approve</button>
                <button onclick="updateStatus(${app.application_id}, 'Rejected')" class="btn btn-danger btn-sm">Reject</button>
            </td>
        </tr>`;
    });
}

// 🎨 STATUS COLORS
function getStatusClass(status) {
    if (status === "Approved") return "bg-success";
    if (status === "Rejected") return "bg-danger";
    if (status === "Pending") return "bg-warning text-dark";
    return "bg-secondary";
}

// 🔄 UPDATE
async function updateStatus(id, status) {
    if (!confirm(`Change status to ${status}?`)) return;

    try {
        const response = await fetch(`${BASE_URL}/admin/applications/${id}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify({ status })
        });

        const result = await response.json();

        alert(result.message);

        loadApplications();

    } catch (error) {
        console.error(error);
    }
}

// 🚪 LOGOUT
function logout() {
    localStorage.clear();
    window.location.href = "login.html";
}

// 🚀 INIT
loadApplications();