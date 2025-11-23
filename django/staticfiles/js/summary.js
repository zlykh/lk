
function FormsetBtnsManagerFactory(prefix) {
    var addFunc = function(event) {
        var form_idx = $('#id_{0}-TOTAL_FORMS'.format(prefix)).val();
        var container_class = "{0}_form well col-xs-12".format(prefix);
        var newFormContainer = $('<div class="{0}"></div>'.format(container_class));
        var newForm = $($('#{0}_empty_form'.format(prefix)).html().replace(/__prefix__/g, form_idx));
        newFormContainer.append(newForm);

        newFormContainer.append($('.{0}_form_btns'.format(prefix)).first().clone(true));
        newFormContainer.hide();

        $('#{0}_form_set'.format(prefix)).append(newFormContainer);
        newFormContainer.fadeIn('slow', function() {
            $(this).find('.form-control').first().focus();
        });
        $('#id_{0}-TOTAL_FORMS'.format(prefix)).val(parseInt(form_idx) + 1);
    };

    var deleteFunc = function(event) {
        var $target = $(event.target).closest('.well');
        var form_idx = $('#id_{0}-TOTAL_FORMS'.format(prefix)).val();
        if ($('.{0}_form'.format(prefix)).length > 1) {
            $target.fadeOut('slow', function(){
                $target.remove();
                $('#id_{0}-TOTAL_FORMS'.format(prefix)).val(parseInt(form_idx) - 1);
            });
        }
        else {
            $target.find('.form-control').val('');
        }
    };

    return {
        'addFunc': addFunc,
        'deleteFunc': deleteFunc,
    }
}


$(function() {
    
    // create delete and add handlers for  
    $("[id$='_form_set']").each(function() {
        var name = $(this).prop('id').match(/(\w+)_form_set/)[1];

        var formHandlers = FormsetBtnsManagerFactory(name);
        $('.{0}_form_add'.format(name)).on('click', formHandlers.addFunc);
        $('.{0}_form_delete'.format(name)).on('click', formHandlers.deleteFunc);
        console.log('.{0}_form_add'.format(name));

    });

    $("#id_birthday").datepicker({ monthNames:
        ["Январь","Февраль","Март","Апрель","Май","Июнь","Июль","Август",
            "Сентябрь","Октябрь","Ноябрь","Декабрь"],
        dayNamesMin: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
        changeYear: true,
        changeMonth: true,
        minDate: new Date(1940,0,1),
        maxDate: new Date(2010,0,1),
        yearRange: '1940:2010',
    });

});