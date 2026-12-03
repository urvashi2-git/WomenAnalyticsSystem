
// ==========================================
// HERANALYTICS - DATABASE CONNECTED DASHBOARD
// ==========================================

// Chart colours
const wine = "#421323";
const burgundy = "#5A2038";
const rose = "#A65378";
const softRose = "#E8C6D1";
const mutedText = "#806B72";
const gridColor = "#EBD7D9";

// HTML elements
const stateFilter = document.getElementById("stateFilter");
const yearFilter = document.getElementById("yearFilter");
const categoryFilter = document.getElementById("categoryFilter");

const totalCasesElement = document.getElementById("totalCases");

const statesCoveredElement = document.querySelector(
    ".stat-card:nth-child(2) h2"
);

const yearsCoveredElement = document.querySelector(
    ".stat-card:nth-child(3) h2"
);

const trendCanvas = document.getElementById("trendChart");
const categoryCanvas = document.getElementById("categoryChart");

let allData = [];
let trendChart;
let categoryChart;

// Convert values to numbers safely
function getCases(item) {
    return Number(item.cases) || 0;
}

// Populate dropdown options from database records
function populateFilter(selectElement, values, defaultLabel) {

    selectElement.innerHTML = "";

    const defaultOption = document.createElement("option");
    defaultOption.value = "All";
    defaultOption.textContent = defaultLabel;
    selectElement.appendChild(defaultOption);

    values.forEach(value => {
        const option = document.createElement("option");
        option.value = String(value);
        option.textContent = String(value);
        selectElement.appendChild(option);
    });
}

// Create charts
// function createCharts() {

//     trendChart = new Chart(trendCanvas, {
//         type: "line",

//         data: {
//             labels: [],
//             datasets: [{
//                 label: "Reported cases",
//                 data: [],
//                 borderColor: burgundy,
//                 backgroundColor: "rgba(166, 83, 120, 0.13)",
//                 pointBackgroundColor: rose,
//                 pointBorderColor: "#FFFFFF",
//                 pointBorderWidth: 3,
//                 pointRadius: 6,
//                 borderWidth: 3,
//                 fill: true,
//                 tension: 0.35
//             }]
//         },


//         options: {
//             responsive: true,
//             maintainAspectRatio: false,

//             plugins: {
//                 legend: {
//                     labels: {
//                         color: wine,
//                         usePointStyle: true
//                     }
//                 }
//             },

//             scales: {
//                 x: {
//                     ticks: { color: mutedText },
//                     grid: { display: false }
//                 },
//                 y: {
//                     beginAtZero: true,
//                     ticks: { color: mutedText },
//                     grid: { color: gridColor }
//                 }
//             }
//         }
//     });

//     categoryChart = new Chart(categoryCanvas, {
//         type: "bar",

//         data: {
//             labels: [],
//             datasets: [{
//                 label: "Reported cases",
//                 data: [],
//                 backgroundColor: [
//                     burgundy,
//                     rose,
//                     softRose
//                 ],
//                 borderRadius: 8,
//                 maxBarThickness: 65
//             }]
//         },

//         options: {
//             responsive: true,
//             maintainAspectRatio: false,

//             plugins: {
//                 legend: { display: false }
//             },

//             scales: {
//                 x: {
//                     ticks: {
//                         color: mutedText,
//                         autoSkip: false
//                     },
//                     grid: { display: false }
//                 },
//                 y: {
//                     beginAtZero: true,
//                     ticks: { color: mutedText },
//                     grid: { color: gridColor }
//                 }
//             }
//         }
//     });
// }


// Create charts
function createCharts() {

    trendChart = new Chart(trendCanvas, {
        type: "line",

        data: {
            labels: [],
            datasets: [{
                label: "Reported Cases",
                data: [],
                borderColor: burgundy,
                backgroundColor: "rgba(166, 83, 120, 0.13)",
                pointBackgroundColor: rose,
                pointBorderColor: "#FFFFFF",
                pointBorderWidth: 2,
                pointRadius: 5,
                borderWidth: 3,
                fill: true,
                tension: 0.35
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    labels: {
                        color: wine,
                        font: {
                            size: 12,
                            weight: "bold"
                        }
                    }
                }
            },

            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Year",
                        color: wine,
                        font: {
                            size: 14,
                            weight: "bold"
                        }
                    },
                    ticks: {
                        color: mutedText
                    },
                    grid: {
                        display: false
                    }
                },

                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: "Number of Reported Cases",
                        color: wine,
                        font: {
                            size: 14,
                            weight: "bold"
                        }
                    },
                    ticks: {
                        color: mutedText
                    },
                    grid: {
                        color: gridColor
                    }
                }
            }
        }
    });


    // Horizontal category chart
    categoryChart = new Chart(categoryCanvas, {
        type: "bar",

        data: {
            labels: [],
            datasets: [{
                label: "Reported Cases",
                data: [],
                backgroundColor: [
                    burgundy,
                    rose,
                    softRose,
                    "#9B647B",
                    "#C28CA1",
                    "#704052"
                ],
                borderRadius: 6,
                maxBarThickness: 30
            }]
        },

        options: {
            indexAxis: "y",
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                x: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: "Number of Reported Cases",
                        color: wine,
                        font: {
                            size: 13,
                            weight: "bold"
                        }
                    },
                    ticks: {
                        color: mutedText
                    },
                    grid: {
                        color: gridColor
                    }
                },

                y: {
                    title: {
                        display: true,
                        text: "Crime Category",
                        color: wine,
                        font: {
                            size: 13,
                            weight: "bold"
                        }
                    },
                    ticks: {
                        color: mutedText,
                        font: {
                            size: 11
                        },
                        autoSkip: false
                    },
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Update dashboard using selected filters
function updateDashboard() {

    const selectedState = stateFilter.value;
    const selectedYear = yearFilter.value;
    const selectedCategory = categoryFilter.value;

    const filteredData = allData.filter(item => {

        const stateMatch =
            selectedState === "All" ||
            item.state === selectedState;

        const yearMatch =
            selectedYear === "All" ||
            String(item.year) === selectedYear;

        const categoryMatch =
            selectedCategory === "All" ||
            item.category === selectedCategory;

        return stateMatch && yearMatch && categoryMatch;
    });

    // Total reported cases
    const totalCases = filteredData.reduce(
        (sum, item) => sum + getCases(item), 0
    );

    // Number of states and years in filtered records
    const statesCount = new Set(
        filteredData.map(item => item.state)
    ).size;

    const yearsCount = new Set(
        filteredData.map(item => String(item.year))
    ).size;

    // Update statistics cards
    totalCasesElement.textContent =
        totalCases.toLocaleString("en-IN");

    statesCoveredElement.textContent = statesCount;
    yearsCoveredElement.textContent = yearsCount;

    // Year-wise chart
    const years = [...new Set(
        allData.map(item => Number(item.year))
            .filter(year => Number.isFinite(year))
    )].sort((a, b) => a - b);

    const trendValues = years.map(year => {

        return filteredData
            .filter(item => Number(item.year) === year)
            .reduce((sum, item) => sum + getCases(item), 0);

    });

    // Category-wise chart
    const categories = [...new Set(
        allData.map(item => item.category).filter(Boolean)
    )].sort();

    const categoryValues = categories.map(category => {

        return filteredData
            .filter(item => item.category === category)
            .reduce((sum, item) => sum + getCases(item), 0);

    });

    // Refresh charts
    trendChart.data.labels = years;
    trendChart.data.datasets[0].data = trendValues;
    trendChart.update();

    categoryChart.data.labels = categories;
    categoryChart.data.datasets[0].data = categoryValues;
    categoryChart.update();
}

// Load database records
async function loadDashboardData() {

    try {

        const response = await fetch("/api/crime-statistics/dashboard");

        if (!response.ok) {
            throw new Error("Unable to fetch dashboard statistics.");
        }

        allData = await response.json();

        if (!Array.isArray(allData)) {
            throw new Error("Invalid dashboard data received.");
        }

        // Get unique states, years and categories
        const states = [...new Set(
            allData.map(item => item.state).filter(Boolean)
        )].sort();

        const years = [...new Set(
            allData.map(item => Number(item.year))
                .filter(year => Number.isFinite(year))
        )].sort((a, b) => a - b);

        const categories = [...new Set(
            allData.map(item => item.category).filter(Boolean)
        )].sort();

        // Populate filters dynamically
        populateFilter(stateFilter, states, "All States");
        populateFilter(yearFilter, years, "All Years");
        populateFilter(categoryFilter, categories, "All Categories");

        // Create charts
        createCharts();

        // Display initial dashboard
        updateDashboard();

    } catch (error) {

        console.error("Dashboard error:", error);

        totalCasesElement.textContent = "Unavailable";

        if (trendCanvas && categoryCanvas) {
            console.error("Check the API and Chart.js connection.");
        }
    }
}

// Listen for filter changes
stateFilter.addEventListener("change", updateDashboard);
yearFilter.addEventListener("change", updateDashboard);
categoryFilter.addEventListener("change", updateDashboard);

// Start dashboard
if (
    stateFilter &&
    yearFilter &&
    categoryFilter &&
    totalCasesElement &&
    statesCoveredElement &&
    yearsCoveredElement &&
    trendCanvas &&
    categoryCanvas &&
    typeof Chart !== "undefined"
) {
    loadDashboardData();
} else {
    console.error("Dashboard HTML elements or Chart.js not found.");
}
