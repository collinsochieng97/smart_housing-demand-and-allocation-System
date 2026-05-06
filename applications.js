const API_URL = "http://127.0.0.1:8000"; // your FastAPI

// Load applications
async function loadApplications() {
    try {
        const response = await fetch(`${API_URL}/applications`, {
            headers: {
                "Content-Type": "application/json",
                // If using auth:
                // "Authorization": `Bearer ${localStorage.getItem("token")}`
            }
        });

        const data = await response.json();

        renderApplications(data);
        updateStats(data);

    } catch (error) {
        console.error("Error loading applications:", error);
    }
}

// Render cards
function renderApplications(applications) {
    const container = document.getElementById("applications-container");
    container.innerHTML = "";

    applications.forEach(app => {
        const card = `
            <div class="app-card">
                <div class="app-card__top">
                    <h4>${app.house_name}</h4>
                    <span class="status ${app.status}">
                        ${app.status.toUpperCase()}
                    </span>
                </div>

                <div class="app-card__body">
                    <p><strong>Applied on:</strong> ${app.applied_on}</p>
                    <p><strong>Price:</strong> KES ${app.price.toLocaleString()}</p>
                </div>

                <div class="app-card__actions">
                    ${getActionButton(app)}
                </div>
            </div>
        `;
        container.innerHTML += card;
    });
}

// Buttons based on status
function getActionButton(app) {
    if (app.status === "approved") {
        return `<button class="btn btn-success btn-sm">Download Allocation</button>`;
    }
    if (app.status === "rejected") {
        return `<button class="btn btn-outline-danger btn-sm">Reapply</button>`;
    }
    return `<button class="btn btn-outline-primary btn-sm">View Details</button>`;
}

// Update stats
function updateStats(applications) {
    let total = applications.length;
    let pending = 0;
    let approved = 0;
    let rejected = 0;

    applications.forEach(app => {
        if (app.status === "pending") pending++;
        if (app.status === "approved") approved++;
        if (app.status === "rejected") rejected++;
    });

    document.getElementById("total-count").innerText = total;
    document.getElementById("pending-count").innerText = pending;
    document.getElementById("approved-count").innerText = approved;
    document.getElementById("rejected-count").innerText = rejected;
}

// Load when page opens
document.addEventListener("DOMContentLoaded", loadApplications);