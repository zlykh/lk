$(document).ready( function() {
    set_disabled_fieldset(false);

    function set_disabled_fieldset(value) {
        $('.form-horizontal').find('fieldset').each(function() {
            $(this).prop("disabled", value);
        });
    }

    $('#id_name').change(function() {
        this.form.submit();
        set_disabled_fieldset(true);
    });


    $('#id_city').change(function() {
         set_disabled_fieldset(true);
         window.location = '?city=' + $('#id_city option:selected').val();
    });
});