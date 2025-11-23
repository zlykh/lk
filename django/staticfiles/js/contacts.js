
$(document).ready(function() {

    ymaps.ready(create_map);
    var office_map;

    function get_selected_office_with_idx() {
       for (var i = 0; i < offices_data.length; ++i) {
           if (+$("#id_office option:selected").val() === +offices_data[i].pk) {
               return [offices_data[i], i];
           }
       }
    }

    function add_info_for_selected_office(selected_office_with_idx) {
        var selected_office = selected_office_with_idx[0];
        var selected_idx = selected_office_with_idx[1];
        var office_info = $('#office-info').find('address');
        office_info.html('');
        var info_item = "<strong>Контактная информация:</strong><br><ul style='list-style-type:none;'>";
        info_item += "<li>Адрес: " + selected_office.fields.address + "<br></li>";
        
        for (var i=0; i < phone_numbers_raw[selected_idx].length; ++i) {
            info_item += "<li>Телефон: ";
            info_item += "<a href='tel:" + phone_numbers_raw[selected_idx][i] + "'>"
                + phone_numbers_pretty[selected_idx][i] + "</a></li>";
        }

        info_item += "</ul>";

        office_info.append(info_item);
        var time_of_work = "<strong>Время работы:</strong><br><ul style='list-style-type:none;'>";
        for (i = 0; i < offices_work_time[selected_idx].length; ++i) {
            time_of_work += "<li>" + offices_work_time[selected_idx][i] + "</li>";
        }
        time_of_work += "</ul>";
        office_info.append(time_of_work);

        if (selected_office.fields.description) {
            var description = "<strong>Информация:</strong><br><ul style='list-style-type:none;'>";
            description += "<li>" + selected_office.fields.description + "</li>";
            description += "</ul>";
            office_info.append(description);
        }

    }

    function put_center_on_selected_office(map) {
        var city_name = $("#id_city option:selected").text();
        for (var i = 0; i < offices_data.length; ++i) {
            if (+$("#id_office option:selected").val() === +offices_data[i].pk) {

                if (!offices_data[i].fields.have_coordinates) {
                    var full_name = city_name + " " + offices_data[i].fields.address;
                    var myGeocoder = ymaps.geocode(full_name);
                    myGeocoder.then(
                        function (res) {
                            map.setCenter(res.geoObjects.get(0).geometry.getCoordinates(), 16, {
                                                 checkZoomRange: true});
                        },
                        function (err) {
                            alert('Ошибка');
                        }
                    );
                }
                else {
                    map.setCenter([offices_data[i].fields.lat, offices_data[i].fields.lon], 16, {checkZoomRange:true});
                }
            }
        }
    }

    function create_markers(map, offices) {
        var city_name = $("#id_city option:selected").text();
        for (var i = 0; i < offices.length; ++i) {
            var full_name = city_name + ", " + offices[i].fields.address;
            if (!offices[i].fields.have_coordinates) {
                var myGeocoder = ymaps.geocode(full_name);
                myGeocoder.then(
                    function (res) {
                        var item  = res.geoObjects.get(0);
                        item.properties.set('hintContent', 'Диагностика-плюс');
                        item.properties.set('balloonContentHeader', 'Диагностика-плюс');
                        item.properties.set('balloonContentBody', res.metaData.geocoder.request);
                        item.options.set('preset', 'islands#redGlyphIcon');
                        item.options.set('iconGlyph', 'plus');
                        item.options.set('iconGlyphColor', 'green');
                        map.geoObjects.add(item);
                    },
                    function (err) {
                        alert('Ошибка');
                    }
                );
            }
            else {
                var placemark = new ymaps.GeoObject({
                        geometry: {
                            type: "Point",
                            coordinates: [offices[i].fields.lat, offices[i].fields.lon]
                        },
                        // Описываем данные геообъекта.
                        properties: {
                            hintContent: 'Диагностика-плюс',
                            balloonContentHeader: 'Диагностика-плюс',
                            balloonContentBody: full_name
                        }
                    }, {
                        // Задаем пресет метки с точкой без содержимого.
                        preset: 'islands#redGlyphIcon',
                        iconGlyph: 'plus',
                        iconGlyphColor: 'green',
                    });
                map.geoObjects.add(placemark);
            }
        }
    }

    function create_map(){
        $("#map-load").html('');
        $('.form-horizontal').find('fieldset').each(function() {
            $(this).prop("disabled", false);
        });
        office_map = new ymaps.Map("map", {
            center: [55.76, 37.64],
            zoom: 7
        });
        create_markers(office_map, offices_data);
        put_center_on_selected_office(office_map);
        add_info_for_selected_office(get_selected_office_with_idx());
    }

    $("#id_city").on('change', function() {
        window.location = '?city=' + this.value;
    });

    $("#id_office").on('change' ,function() {
        put_center_on_selected_office(office_map);
        add_info_for_selected_office(get_selected_office_with_idx());
    });
});

