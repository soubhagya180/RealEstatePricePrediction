function getBathValue() {
    var uiBathrooms = document.getElementsByName("bath");
    for(var i in uiBathrooms) {
      if(uiBathrooms[i].checked) {
          return parseInt(uiBathrooms[i].value);
      }
    }
    return -1; // Invalid Value
}
  
function getBHKValue() {
    var uiBHK = document.getElementsByName("bhk");
    for(var i in uiBHK) {
        if(uiBHK[i].checked) {
            return parseInt(uiBHK[i].value);
        }
    }
    return -1; // Invalid Value
}

function getBalconyValue() {
    var uiBalcony = document.getElementsByName("balcony");
    for(var i in uiBalcony) {
        if(uiBalcony[i].checked) {
            return parseInt(uiBalcony[i].value);
        }
    }
    return -1; // Invalid Value
}

function onClickedEstimatePrice() {
    console.log("Estimate price button clicked");
    var sqft = document.getElementById("uiSqft");
    var bhk = getBHKValue();
    var bathrooms = getBathValue();
    var balcony = getBalconyValue();
    var location = document.getElementById("uiLocations");
    var priceResult = document.getElementById("priceResult");
    var resultDiv = document.getElementById("uiEstimatedPrice");

    if(!sqft.value || !location.value) {
        priceResult.innerHTML = "Please fill all fields!";
        resultDiv.classList.add("show");
        return;
    }

    // Set loading state
    priceResult.innerHTML = "Calculating...";
    resultDiv.classList.add("show");
    
    var url = "/predict_home_price";

    $.post(url, {
        total_sqft: parseFloat(sqft.value),
        bhk: bhk,
        bath: bathrooms,
        balcony: balcony,
        location: location.value
    },function(data, status) {
        console.log(data.estimated_price);
        priceResult.innerHTML = "₹ " + data.estimated_price.toString() + " Lakhs";
    }).fail(function() {
        priceResult.innerHTML = "Error fetching prediction.";
    });
}

function onPageLoad() {
    console.log( "document loaded" );
    var url = "/get_location_names";
    
    $.get(url,function(data, status) {
        if(data) {
            var locations = data.locations;
            $('#uiLocations').empty();
            var opt = new Option("Choose a Location...", "");
            opt.disabled = true;
            opt.selected = true;
            $('#uiLocations').append(opt);
            
            for(var i in locations) {
                // capitalize the location name nicely
                var locName = locations[i].split(' ').map(function(word) {
                    if (word.length === 0) return '';
                    return word.charAt(0).toUpperCase() + word.slice(1);
                }).join(' ');

                var opt = new Option(locName, locations[i]);
                $('#uiLocations').append(opt);
            }
        }
    });

    document.getElementById("uiSqft").addEventListener("keypress", function(event) {
        if (event.key === "Enter") {
            event.preventDefault();
            onClickedEstimatePrice();
        }
    });
}

window.onload = onPageLoad;
