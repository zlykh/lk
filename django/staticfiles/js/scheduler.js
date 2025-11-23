/**
 * Created by xkey on 16.03.17.
 */


/*
 load data for office
 */
function loadOfficeData(officeID) {
    $.ajax(
        {
            url: "",

        }
    )
}


// show full info
$('#modal_scheduler').on('show.bs.modal', function (event) {
    var button = $(event.relatedTarget);
    var params =  {doctor: button.attr('value')};
    var modal = $(this);
    modal.find('.modal-title').text('Подождите, идет загрузка');
    var body = $('#modal_scheduler_body');
    body.html('');
    body.append($('<div class="loading"><!-- loading animation --></div>'));
    $.ajax({
        url: "/api/doctor_info/",
        dataType: "json",
        data: $.param(params, true),
        success: function (data)
        {
            modal.find('.modal-title').text(data.name || "Что-то пошло не так. Попробуйте перезагрузить страницу");
            $('#modal_scheduler_body .loading').fadeOut(500, function () {
                $('#modal_scheduler_body').append("<p>" + data.schedule + "</p>");
                $('#modal-info-body').fadeIn(500);
            });
        }
    });
});

function filtersDoctorsReq() {
    var filterParams = {};
    $('.filter input:checked').each(function() {
        var item = $(this).val().split('_');
        filterParams[item[0]] = item[1];
    });

    $('#doctors_list').html('');
    var $newdiv = $('<div class="loading"><!-- loading animation --></div>');
    $('#doctors_list').append($newdiv);

    $.ajax({
        url: window.location.href.split('?')[0],
        dataType: "html",
        data: $.param(filterParams),
        success: function (data) {
            $('#doctors_list').fadeOut(500, function() {
                $(this).html(data).fadeIn(500, function () {

                });
            });
        },
        error: () => {
            $('#doctors_list').html("<h3>Ошибка загрузки</h3>");
        }
    });
}

$(function () {
    $('.filter input').each(function() {
        $(this).on('click', function() {
            filtersDoctorsReq();
        });
    });
});