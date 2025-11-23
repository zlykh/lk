function scrollToAnchor(aid){
    var aTag = $("a[name='"+ aid +"']");
    $('html,body').animate({scrollTop: aTag.offset().top - 150},'slow');
}

// check that get parameter is exists. if it'is return his value, otherwise - undefined
function getUrlParameter(sParam) {
    var sPageURL = decodeURIComponent(window.location.search.substring(1)),
        sURLVariables = sPageURL.split('&'),
        sParameterName,
        i;

    for (i = 0; i < sURLVariables.length; i++) {
        sParameterName = sURLVariables[i].split('=');

        if (sParameterName[0] === sParam) {
            return sParameterName[1] === undefined ? true : sParameterName[1];
        }
    }
};

function mobile_init() {
    $(".collapsible").removeClass("in");
    if (getUrlParameter('search')) {
        scrollToAnchor('services_list');
    }
}

$(document).ready(function() {
    var getFilterParams = function() {

        var get_input_pk = function(selector) {
            var result = [];
            $( selector).each(function( index ) {
                result.push($(this).attr('value'));
            });
            return result
        };
        var result = {};

        result.city = get_input_pk("#id_city input:checked")[0];
        result.offices = get_input_pk("#id_offices input:checked");
        result.departments = get_input_pk("#id_departments input:checked");
        result.type = get_input_pk("#id_type input:checked");

        return result
    };

    var loadServicesCategory = function (value) {
        $('#services_list').html('');
        var $newdiv = $('<div class="loading"><!-- loading animation --></div>');
        $('#services_list').append($newdiv);

        $.ajax(
            {
                url: window.location.href.split('?')[0],
                dataType: "html",
                data: $.param({'category': value}, true),
                success: function (data) {
                    $('#services_list').fadeOut(500, function() {
                        $(this).html(data).fadeIn(500, function () {
                            $('.cart_item').on('click', function () {
                                addToCard($(this));
                            });
                        });
                    });
                }
            });
    };

    // mobile init
    if( $("#xs-check").is(":visible") ) {
        mobile_init();
    }

    var termTemplate = "<span class='ui-autocomplete-term'>%s</span>";

    $('[id^="category"]').each( function () {

        $(this).on('shown.bs.collapse', function() {
            loadServicesCategory($(this).data('value'));
        });
        $(this).click(function () {

            var showCurrentCategory = function (currentCategory) {
                $('[id^="category"]').each( function () {
                    if (this !== currentCategory.get(0)) {
                        $(this).children('.collapse').collapse('hide');
                    }
                });

                $('[id^="subcategory"]').each( function() {
                    $(this).prop('checked', false);
                });
            };
            showCurrentCategory($(this));
            if (!($(this).children('a').hasClass('subcategories'))) {
                loadServicesCategory($(this).data('value'));
                scrollToAnchor('services_list');
            }
        })
    });

    $('[id^="filter_id"]').each( function () {
        $(this).bind('click', function(e) {
            e.stopPropagation();
        })

    });

    $('[id^="subcategory"]').each( function () {
        $(this).click(function () {
            loadServicesCategory($(this).val());
            scrollToAnchor('services_list');
        })
    });

    $("#btn_search").click(function() {
        var filter_params = {};
        filter_params.search = $("#search_input").val();
        req = $.param(filter_params, true);
        window.location = '?' + req;
    });

    $('#search_input').keypress(function (e) {
        var key = e.which;
        if(key == 13)  // the enter key code
        {
            $("#btn_search").click();
            return false;
        }
    });

    $('#search_input').autocomplete({
        source: function (request, response)
        {
            var filter_params = {};
            filter_params.term = request.term;
            $.ajax({
                url: "/api/search_service/",
                dataType: "json",
                data: $.param(filter_params, true),
                success: function (data)
                {
                    response(data);
                }
            });
        },
        minLength: 2,
        open: function(e,ui) {
            var
                acData = $(this).data('uiAutocomplete');
            styledTerm = termTemplate.replace('%s', acData.term);

            acData
                .menu
                .element
                .find('li')
                .each(function() {
                    var me = $(this);
                    me.html( me.text().replace(acData.term, styledTerm) );
                });
        },

        select: function (e, ui) {
            var filter_params = {};
            filter_params.search = ui.item.label;
            req = $.param(filter_params, true);
            window.location = '?' + req;
        }
    });

    //popover init
    $(function () {
        $('[data-toggle="popover"]').popover()
    })

});