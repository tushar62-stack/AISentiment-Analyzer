async function analyzeText() {
    const text = document.getElementById("textInput").value.trim();
    const button = document.getElementById("analyzeButton");

    if (!text) {
        alert("Please enter some text!");
        return;
    }

    // Show loading state
    if (button) {
        button.disabled = true;
        button.textContent = "Analyzing...";
    }

    try {
        const response = await fetch("/analyze", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({text})
        });

        let data;
        try {
            data = await response.json();
        } catch (jsonError) {
            console.error("JSON parse error:", jsonError);
            throw new Error("Server returned invalid response. Please check server console.");
        }

        if (response.ok) {
            // Show results
            document.getElementById("resultBox").style.display = "block";
            document.getElementById("label").innerText = data.label;
            document.getElementById("label").style.color = 
                data.label === "POSITIVE" ? "#28a745" : 
                data.label === "NEGATIVE" ? "#dc3545" : "#ffc107";
            document.getElementById("score").innerText = data.score.toFixed(3);

            // Immediately add to history and update chart
            addToHistory(data);
            
            // Also refresh from server to get all records
            loadHistory();
        } else {
            alert("Error: " + (data.error || "Something went wrong. Please check the server console for details."));
            console.error("Error response:", data);
        }
    } catch (error) {
        console.error("Error:", error);
        alert("Error: " + (error.message || "Failed to connect to server. Please make sure the Flask server is running and try again."));
    } finally {
        // Restore button state
        if (button) {
            button.disabled = false;
            button.textContent = "Analyze Sentiment";
        }
    }
}


// Store current session data in memory
let sessionHistory = [];

function addToHistory(item) {
    // Add to session history
    sessionHistory.unshift(item); // Add to beginning
    // Keep only last 20
    if (sessionHistory.length > 20) {
        sessionHistory.pop();
    }
    
    // Update display immediately
    updateHistoryDisplay(sessionHistory);
    updateChart(sessionHistory);
}

function updateHistoryDisplay(items) {
    const historyList = document.getElementById("historyList");
    if (!historyList) return;
    
    historyList.innerHTML = "";
    
    if (!items || items.length === 0) {
        historyList.innerHTML = "<li style='color: #666; font-style: italic;'>No history yet. Analyze some text to see results here!</li>";
        return;
    }
    
    items.forEach(item => {
        if (!item.label || !item.score || !item.text) return;
        
        const li = document.createElement("li");
        li.innerText = `[${item.label}] (${parseFloat(item.score).toFixed(2)}): ${item.text.substring(0, 100)}${item.text.length > 100 ? '...' : ''}`;
        historyList.appendChild(li);
    });
}

function updateChart(items) {
    const chartOrder = ["POSITIVE", "NEUTRAL", "NEGATIVE"];
    const summary = {
        POSITIVE: 0,
        NEUTRAL: 0,
        NEGATIVE: 0
    };
    
    items.forEach(item => {
        if (item.label && summary[item.label] !== undefined) {
            summary[item.label] += 1;
        }
    });
    
    const labels = chartOrder;
    const counts = labels.map(label => summary[label]);
    
    renderChart(labels, counts);
}

async function loadHistory() {
    try {
        const response = await fetch("/history?limit=20");
        
        if (!response.ok) {
            console.error("History endpoint error:", response.status);
            showEmptyHistory();
            return;
        }
        
        const data = await response.json();

        // Merge server data with session history (avoid duplicates)
        const allItems = [...sessionHistory];
        const serverIds = new Set(sessionHistory.map(item => item._id).filter(id => id));
        
        if (data && Array.isArray(data)) {
            data.forEach(item => {
                // Add server items that aren't already in session history
                if (item._id && !serverIds.has(item._id)) {
                    allItems.push(item);
                } else if (!item._id) {
                    // Items without _id might be duplicates, check by text and label
                    const isDuplicate = allItems.some(existing => 
                        existing.text === item.text && 
                        existing.label === item.label &&
                        Math.abs(existing.score - item.score) < 0.01
                    );
                    if (!isDuplicate) {
                        allItems.push(item);
                    }
                }
            });
        }
        
        // Sort by created_at if available, otherwise keep order
        allItems.sort((a, b) => {
            if (a.created_at && b.created_at) {
                return new Date(b.created_at) - new Date(a.created_at);
            }
            return 0;
        });
        
        // Keep only last 20
        const displayItems = allItems.slice(0, 20);
        
        // Update session history
        sessionHistory = displayItems;
        
        // Update display
        updateHistoryDisplay(displayItems);
        updateChart(displayItems);
    } catch (error) {
        console.error("Error loading history:", error);
        showEmptyHistory();
    }
}

function showEmptyHistory() {
    sessionHistory = [];
    updateHistoryDisplay([]);
    updateChart([]);
}


let chartInstance = null;

function renderChart(labels, counts) {
    const ctx = document.getElementById("chartCanvas");
    
    if (!ctx) {
        console.error("chartCanvas element not found");
        return;
    }

    // Check if Chart.js is loaded
    if (typeof Chart === 'undefined') {
        console.error("Chart.js is not loaded");
        return;
    }

    if (chartInstance !== null) {
        chartInstance.destroy();
        chartInstance = null;
    }

    try {
        chartInstance = new Chart(ctx, {
            type: "bar",
            data: {
                labels: labels,
                datasets: [{
                    label: "Sentiment Count (last 20)",
                    data: counts,
                    backgroundColor: labels.map(label => {
                        if (label === "POSITIVE") return "#28a745";
                        if (label === "NEGATIVE") return "#dc3545";
                        return "#ffc107";
                    }),
                    borderColor: labels.map(label => {
                        if (label === "POSITIVE") return "#1e7e34";
                        if (label === "NEGATIVE") return "#c82333";
                        return "#e0a800";
                    }),
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0,
                            stepSize: 1
                        },
                        title: {
                            display: true,
                            text: "Number of entries"
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: "Sentiment Type"
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: true,
                        position: 'top'
                    },
                    tooltip: {
                        enabled: true
                    }
                }
            }
        });
        console.log("Chart rendered successfully with data:", counts);
    } catch (error) {
        console.error("Error rendering chart:", error);
        console.error("Chart.js version:", Chart ? Chart.version : "not loaded");
    }
}


// Load history automatically on page open
window.onload = loadHistory;