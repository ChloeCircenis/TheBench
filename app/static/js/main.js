const formTitle = document.getElementById("form-title");
const submitButton = document.getElementById("submit-button");
const cancelButton = document.getElementById("cancel-button");
const API_URL = "/api/friends";

let editingNickname = null;

const pillars = {
    emotional_support: "Emotional Support",
    trust: "Trust",
    reliability: "Reliability",
    reciprocity: "Reciprocity",
    quality_time: "Quality Time"
};

const form = document.getElementById("friend-form");
const friendList = document.getElementById("friend-list");
const message = document.getElementById("message");


// Retrieve friends from the API
async function loadFriends() {
    try {
        const response = await fetch(API_URL);

        if (!response.ok) {
            throw new Error("Unable to retrieve friends.");
        }

        const friends = await response.json();
        displayFriends(friends);

    } catch (error) {
        message.textContent = error.message;
    }
}


// Submit a new friend

async function saveFriend(event) {
    event.preventDefault();

    const formData = new FormData(form);

    const friend = {
        nickname: formData.get("nickname").trim()
    };

    if (!friend.nickname) {
        message.textContent = "Please enter a nickname.";
        return;
    }

    for (const pillar of Object.keys(pillars)) {
        friend[pillar] = Number(formData.get(pillar));
    }

    const isEditing = editingNickname !== null;

    const url = isEditing
        ? `${API_URL}/${encodeURIComponent(editingNickname)}`
        : API_URL;

    try {
        const response = await fetch(url, {
            method: isEditing ? "PUT" : "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(friend)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Unable to save friend.");
        }

        resetForm();

        message.textContent = isEditing
            ? "Friend updated successfully!"
            : "Friend added successfully!";

        await loadFriends();

    } catch (error) {
        message.textContent = error.message;
    }
}



// Display all friends
function displayFriends(friends) {
    friendList.replaceChildren();

    if (friends.length === 0) {
        friendList.textContent = "No friends added yet.";
        return;
    }

    for (const friend of friends) {
        const card = document.createElement("article");
        card.className = "friend-card";

        const heading = document.createElement("h3");
        heading.textContent = friend.nickname;
        card.appendChild(heading);

        let total = 0;

        for (const [key, label] of Object.entries(pillars)) {
            const rating = document.createElement("p");
            rating.textContent = `${label}: ${friend[key]}/5`;

            card.appendChild(rating);
            total += friend[key];
        }

        const score = document.createElement("strong");
        score.textContent =
            `Overall Score: ${(total / 5).toFixed(1)}/5`;
        
        const actions = document.createElement("div");
        actions.className = "friend-actions";

        const editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.addEventListener("click", () => editFriend(friend));

        const deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.addEventListener("click", () => {
            deleteFriend(friend.nickname);
        });

        actions.appendChild(editButton);
        actions.appendChild(deleteButton);

        card.appendChild(actions);
        card.appendChild(score);
        friendList.appendChild(card);
    }
}


function editFriend(friend) {
    editingNickname = friend.nickname;

    form.elements["nickname"].value = friend.nickname;

    for (const pillar of Object.keys(pillars)) {
        form.elements[pillar].value = friend[pillar];
    }

    formTitle.textContent = `Edit ${friend.nickname}`;
    submitButton.textContent = "Save Changes";
    cancelButton.hidden = false;
    message.textContent = "";

    form.scrollIntoView({ behavior: "smooth" });
}


function resetForm() {
    editingNickname = null;

    form.reset();

    formTitle.textContent = "Add a Friend";
    submitButton.textContent = "Add Friend";
    cancelButton.hidden = true;
    message.textContent = "";
}


async function deleteFriend(nickname) {
    const confirmed = window.confirm(
        `Are you sure you want to delete ${nickname}?`
    );

    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch(
            `${API_URL}/${encodeURIComponent(nickname)}`,
            { method: "DELETE" }
        );

        if (!response.ok) {
            throw new Error("Unable to delete friend.");
        }

        if (editingNickname === nickname) {
            resetForm();
        }

        message.textContent = "Friend deleted successfully!";

        await loadFriends();

    } catch (error) {
        message.textContent = error.message;
    }
}


async function loadAnalytics() {
    const container = document.getElementById(
        "analytics-results"
    );

    try {
        const response = await fetch("/api/analytics");

        if (response.status === 202) {
            container.textContent = "Analytics pending...";
            return;
        }

        if (!response.ok) {
            throw new Error("Unable to retrieve analytics.");
        }

        const data = await response.json();

        container.replaceChildren();

        function addMetric(label, value) {
            const element = document.createElement("p");
            element.textContent = `${label}: ${value}`;
            container.appendChild(element);
        }

        addMetric("Total Friends", data.total_friends);

        addMetric(
            "Average Friendship Score",
            data.average_score === null
                ? "N/A"
                : `${data.average_score}/5`
        );

        for (const [key, label] of Object.entries(pillars)) {
            const average = data.pillar_averages[key];

            addMetric(
                label,
                average === null ? "N/A" : `${average}/5`
            );

            addMetric(
                "Highest Rated",
                data.strongest_friends[key].join(", ") || "N/A"
            );
        }

        addMetric(
            "Strongest Pillars",
            data.strongest_pillars
                .map(key => pillars[key])
                .join(", ") || "N/A"
        );

        addMetric(
            "Areas for Growth",
            data.weakest_pillars
                .map(key => pillars[key])
                .join(", ") || "N/A"
        );

    } catch (error) {
        container.textContent = error.message;
    }
}


async function pollAnalytics() {
    await loadAnalytics();
    setTimeout(pollAnalytics, 3000);
}

document.addEventListener(
    "DOMContentLoaded",
    pollAnalytics
);


// Register event listeners
form.addEventListener("submit", saveFriend);
cancelButton.addEventListener("click", resetForm);

document.addEventListener("DOMContentLoaded", loadFriends);