async function predict() {
    const attendance = parseFloat(document.getElementById("attendance").value);
    const shift = parseInt(document.getElementById("shift").value);
    const weather = parseInt(document.getElementById("weather").value);
    const distance = parseFloat(document.getElementById("distance").value);
    const gender = parseInt(document.getElementById("gender").value);

    const payload = {
        attendance_rate: attendance,
        shift_time: shift,
        weather: weather,
        distance_km: distance,
        gender: gender
    };

    try {
        const res = await fetch("/predict_no_show", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (data.error) {
            alert("Error: " + data.error);
            return;
        }

        const prob = data.no_show_probability;
        const percent = (prob * 100).toFixed(1);

        const resultCard = document.getElementById("result_card");
        const resultText = document.getElementById("result_text");
        const resultMsg = document.getElementById("result_message");

        resultCard.classList.remove("hidden");
        resultText.innerText = `Estimated No-Show Probability: ${percent}%`;

        if (prob > 0.7) {
            resultMsg.innerText = "High risk – consider backup cab / dynamic pooling.";
            resultMsg.className = "tag danger";
        } else if (prob > 0.4) {
            resultMsg.innerText = "Medium risk – monitor and keep flexible routing.";
            resultMsg.className = "tag warning";
        } else {
            resultMsg.innerText = "Low risk – normal assignment is fine.";
            resultMsg.className = "tag success";
        }

    } catch (err) {
        console.error(err);
        alert("Something went wrong while predicting.");
    }
}

async function optimizeRoute() {
    // Sample employee data to simulate a shift
    const sampleEmployees = [
        {name: "Amit",  distance_km: 4.5,  gender: "M"},
        {name: "Priya", distance_km: 12.2, gender: "F"},
        {name: "Ravi",  distance_km: 3.1,  gender: "M"},
        {name: "Neha",  distance_km: 18.0, gender: "F"},
        {name: "Karan", distance_km: 9.3,  gender: "M"},
        {name: "Simran",distance_km: 6.7,  gender: "F"},
    ];

    try {
        const res = await fetch("/optimize_route", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({employees: sampleEmployees})
        });

        const data = await res.json();

        if (data.error) {
            alert("Error: " + data.error);
            return;
        }

        const routesDiv = document.getElementById("route_output");
        routesDiv.innerHTML = "";

        data.optimized_routes.forEach(route => {
            const card = document.createElement("div");
            card.className = "route-card";

            const title = document.createElement("h3");
            title.innerText = `${route.route_id} – Max Distance: ${route.max_distance_km} km`;
            card.appendChild(title);

            const meta = document.createElement("p");
            meta.className = "route-meta";
            meta.innerText = route.has_female_employee
                ? "Includes female employee – apply safety & time rules."
                : "No female employees – standard routing.";
            card.appendChild(meta);

            const list = document.createElement("ul");
            route.employees.forEach(emp => {
                const li = document.createElement("li");
                li.innerText = `${emp.name} – ${emp.distance_km} km – ${emp.gender}`;
                list.appendChild(li);
            });
            card.appendChild(list);

            routesDiv.appendChild(card);
        });

    } catch (err) {
        console.error(err);
        alert("Something went wrong while optimizing routes.");
    }
}
