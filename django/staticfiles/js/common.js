if (!String.prototype.format) {
    String.prototype.format = function() {
        var args = arguments;
        return this.replace(/{(\d+)}/g, function(match, number) {
            return typeof args[number] != 'undefined'
                ? args[number]
                : match
                ;
        });
    };
}

var animating = false;

function addToCard(caller) {
    if (!animating) {
        animating = true;
        caller.find('span').hide();
        caller.find('svg').show();
        var item_id = caller.attr('id').slice(9);

        if (caller.attr('data_action')==='add') {
            var item = caller.parent();
            shopping_cart_request(item_id, 'add', caller);
        }
        else if (caller.attr('data_action')==='remove') {
            shopping_cart_request(item_id, 'remove', caller);
        }
        caller.find('path').eq(0).animate({
            //draw the check icon
            'stroke-dashoffset':0
            }, 300, function(){
                setTimeout(function() {
                    caller.find('span').show();
                    caller.find('svg').hide();
                    caller.find('path').css('stroke-dashoffset', '19.79');
                    animating = false;
                },  200)
            }) ;
    }
}

function switch_cart_action(element) {
    if (element.attr("data_action")==="add") {
        element.attr("data_action", "remove");
        element.find(".glyphicon").removeClass("glyphicon-shopping-cart");
        element.find(".glyphicon").addClass("glyphicon-remove");
        element.attr("title", "Удалить из корзины");
    }
    else if (element.attr("data_action")==="remove") {
        element.attr("data_action", "add");
        element.find(".glyphicon").removeClass("glyphicon-remove");
        element.find(".glyphicon").addClass("glyphicon-shopping-cart");
        element.attr("title", "Добавить в корзину");
    }
}

function shopping_cart_request(item_id, action, element) {
    var params = {};
    var result = {};
    params.item_id = item_id;
    params.action = action;
    $.ajax(
    {
        url: "/api/add_to_cart/",
        dataType: "json",
        type: "POST",
        data: $.param(params, true),
        success: function (data)
        {
            if (data.need_select_type === true) {
                $('#select_service_type').modal("toggle");
            } else {
                if (action === 'add' || action === 'remove') {
                    $('#a_total_price').text(data.total_price + ' руб.');
                    var item = $('#cart_item' + item_id);
                    switch_cart_action(item);
                    if (element.hasClass('shopping_basket_remove_item')) {
                        fill_shopping_basket_modal_wnd(data);
                    }
                }
                if (action === 'show_basket') {
                    fill_shopping_basket_modal_wnd(data);
                }
            }
        }
    });
}

function getCookie(name) {
    var cookieValue = null;
    if (document.cookie && document.cookie != '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = jQuery.trim(cookies[i]);
            // Does this cookie string begin with the name we want?
            if (cookie.substring(0, name.length + 1) == (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function csrfSafeMethod(method) {
    // these HTTP methods do not require CSRF protection
    return (/^(GET|HEAD|OPTIONS|TRACE)$/.test(method));
}

function fill_shopping_basket_modal_wnd(data) {
    $('#shopping_basket').find('.modal-title').text('Заказы');
    $('#shopping_basket_body').html('');
    var orders = data.orders;
    for (var i = 0; i < orders.length; ++i) {
        var new_element = "<div class='row'><div class='col-xs-9'>";
        new_element += orders[i].name + "</div><div class='col-xs-2'><div class='pull-right'>" + orders[i].price + "</div></div>";
        new_element += "<div class='col-xs-1'><a href='javascript:void(0)' title='Удалить' class='pull-right shopping_basket_remove_item'  value='" +
         orders[i].id +"'><span class='glyphicon glyphicon-remove' aria-hidden='true'></span></a></div></div>";
        var shopping_basket_body = $('#shopping_basket_body').append($(new_element));
    }

    try {
        shopping_basket_body.find('a').on('click', function () {
            var item_id = +$(this).attr('value');
            shopping_cart_request(item_id, 'remove', $(this));
        });
    }
    catch (e) {
        $('#shopping_basket_body').append($('<div>Корзина пуста</div>'));
    }

    var supported_items = data.supported_items;
    if (supported_items.length > 0) {
        $('#shopping_basket_body').append($('<hr>'));
        for (var i = 0; i < supported_items.length; ++i) {
            var new_element = "<div class='row'><div class='col-xs-9'>";
            new_element += "Забор и обработка материала (" + supported_items[i].name.toLowerCase() +
            ") </div><div class='col-xs-2'><div class='pull-right'>" +  supported_items[i].price + "</div></div>";

            var shopping_basket_body = $('#shopping_basket_body').append($(new_element));
        }
    }

    $('#shopping_basket_body').append($('<hr>'));
    var total_element = "<div class='row'><div class='col-xs-9'>ИТОГО:</div><div class='col-xs-2'><div class='pull-right'>" +
        data.total_price + "</div></div></div>";
    $('#shopping_basket_body').append($(total_element));
    $('#shopping_basket_body').append("<hr/>");
    var offices_element = "<div class='row'><div class='col-xs-12'>";
    if ( (data.branches.length > 0) && (orders.length > 0)) {
        offices_element += "Все выбранные услуги доступны в следующих филиалах:<ul>";
        for (i = 0; i < data.branches.length; ++i) {
            offices_element += "<li>" + data.branches[i] + "</li>";
        }
        offices_element += "</ul>"
    } else {
        offices_element += "К сожалению, нет ни одного филиала в которых доступны все выбранные вами услуги. <br/>" +
            "Список доступных филиалов для каждой услуги можно увидеть нажав кнопку 'Подробнее' в разделе 'Услуги и цены'";
    }
    offices_element += "</div></div>";
    $('#shopping_basket_body').append($(offices_element));
}

$(document).ready(function(){

    $('#shopping_basket').on('show.bs.modal', function (event) {
        var modal = $(this);
        modal.find('.modal-title').text('Подождите, идет загрузка');
        $('#shopping_basket_body').html('');
        var $newdiv = $('<div class="loading"><!-- loading animation --></div>');
        $('#shopping_basket_body').append($newdiv);
        shopping_cart_request(0, 'show_basket', $(this));
    });

    var csrftoken = getCookie('csrftoken');
    $.ajaxSetup({
        beforeSend: function(xhr, settings) {
            if (!csrfSafeMethod(settings.type) && !this.crossDomain) {
                xhr.setRequestHeader("X-CSRFToken", csrftoken);
            }
        }
    });

    $('.cart_item').on('click',function(){
        addToCard($(this));
    });

    // show full info
    $('#info_modal').on('show.bs.modal', function (event) {
        var button = $(event.relatedTarget);
        var params =  {service: button.attr('value')};
        var modal = $(this);
        modal.find('.modal-title').text('Подождите, идет загрузка');
        $('#modal-info-body').html('');
        var $newdiv = $('<div class="loading"><!-- loading animation --></div>');
        $('#modal-info-body').append($newdiv);
        $.ajax(
        {
            url: "/api/info_service/",
            dataType: "json",
            data: $.param(params, true),
            success: function (data)
            {
                modal.find('.modal-title').text(data.name || "Что-то пошло не так. Попробуйте перезагрузить страницу");
                $('#modal-info-body .loading').fadeOut(500, function () {

                    $('#modal-info-body').append("<p>Цена: " + (data.price || "ошибка загрузки") + " руб.</p>");

                    if (data.material) {
                        $('#modal-info-body').append("<p>Материал для исследования: " + (data.material || "ошибка загрузки") + "</p>");
                        if (data.material == "Кровь из вены" ) {
                            $('#modal-info-body').append("<p><b>Внимание!</b> Забор крови осуществляется до 12 часов</p>");
                            }
                    }

                    if (data.time_to_done) {
                        $('#modal-info-body').append("<p>Время выполнения: " + (data.time_to_done || "ошибка загрузки") + "</p>");
                    }

                    var offices_desc = "Филиалы: <ul>";
                    for (var i = 0; i < data.offices.length; ++i) {
                        offices_desc += "<li>" + data.offices[i] + "</li>";
                    }

                    offices_desc += "</ul>";


                    $('#modal-info-body').append(offices_desc)
                    if (data.descr) {
                        $('#modal-info-body').append('<p>Описание:<br><div class="col-xs-offset-1">'
                            + data.descr + '</div></p>')
                    }

                    if (data.in_orders) {
                        $('#info_modal_main_btn').text("Удалить из корзины");
                        $('#info_modal_main_btn').attr("data_action", "remove");

                    }
                    else {
                        $('#info_modal_main_btn').text("Добавить в корзину");
                        $('#info_modal_main_btn').attr("data_action", "add");
                    }
                    $('#info_modal_main_btn').attr("value", params.service);

                    $('#modal-info-body').fadeIn(500);
                });
            }
        });

    });

    $('#info_modal_main_btn').on('click', function() {
        var item_id = +$(this).attr("value");
        if ($(this).attr("data_action") === "remove") {
            shopping_cart_request(item_id, "remove", $(this));
            $('#info_modal').modal("toggle");
        }
        else if ($(this).attr("data_action") === "add") {
            shopping_cart_request(item_id, "add", $(this));
            $('#info_modal').modal("toggle");
        }
        return false;
    });
});