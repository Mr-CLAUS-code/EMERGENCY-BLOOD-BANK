function searchBlood() {

    let bloodGroup = document.getElementById("blood-group").value;
    let location = document.getElementById("location").value;

    let result = document.getElementById("search-result");

    if (bloodGroup === "" || location === "") {
        alert("Please enter blood group and location.");
        result.textContent = "";
        return;
    }

    result.textContent =
        "Searching for " + bloodGroup + " blood in " + location + "...";

    alert("Blood search submitted successfully!");
}