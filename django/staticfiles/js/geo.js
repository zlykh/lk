
function checkCity(lat, lon) {
    function calcDistance(lat1, lon1, lat2, lon2) {
        var R = 6371; // Radius of the earth in km
        var dLat = deg2rad(lat2-lat1);  // deg2rad below
        var dLon = deg2rad(lon2-lon1);
        var a = Math.sin(dLat/2) * Math.sin(dLat/2) +
                Math.cos(deg2rad(lat1)) * Math.cos(deg2rad(lat2)) *
                Math.sin(dLon/2) * Math.sin(dLon/2);
        var c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
        var d = R * c; // Distance in km
        return d;
    }

    function deg2rad(deg) {
      return deg * (Math.PI/180)
    }

    function changeCityRequest(city) {
        $("#city_select").val(city.pk).prop('selected', true);
        $('#city_select_modal').modal();
    }
    var minDistance = Infinity;
    var minDistanceIdx = 0;

    if (window.cities) {
        for (var i = 0; i < cities.length; ++i) {
            var city_lat = cities[i].fields.lat;
            var city_lon = cities[i].fields.lon;
            var distance = calcDistance(lat, lon, city_lat, city_lon);
            if (distance < minDistance) {
                minDistance = distance;
                minDistanceIdx = i;
            }
        }

        if (minDistance < 350) { //kilometers, max distance to select city
            if (cities[minDistanceIdx].pk !== currCity.pk) {
                changeCityRequest(cities[minDistanceIdx]);
            }
        }
    }
}

function changeCity(cityId) {
    window.location = '/?city=' + cityId;
}

$(function () {
    if (needCityDetect && window.sessionStorage) {
        if (!sessionStorage['wasCoordinatesReq']) {
            if (navigator.geolocation) {
                navigator.geolocation.getCurrentPosition(
                    function (position) {
                        sessionStorage['hasCoordinates'] = true;
                        sessionStorage['lat'] = position.coords.latitude;
                        sessionStorage['lon'] = position.coords.longitude;
                        checkCity(position.coords.latitude, position.coords.longitude);
                        sessionStorage['wasCoordinatesReq'] = true;
                    },
                    function (error) {
                        sessionStorage['hasCoordinates'] = false;
                        sessionStorage['wasCoordinatesReq'] = true;
                        }
                )
            }
        }
    }

    // change city func
    $('#city_select_btn').on('click', function() {
        var selectedCityIdx = +$('#city_select option:selected').val();
        if (selectedCityIdx) {
            if (selectedCityIdx )
            changeCity(selectedCityIdx);
        }
    });
});
