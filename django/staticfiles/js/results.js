$(document).ready(function(){
    $('#id_receive_method').closest('fieldset').prop('disabled', false);

    $('#id_auth_code').mask('AAAA-AAAA-AAAAA', {placeholder: "____-____-_____"});

    $('#id_receive_method').change(function() {
        var val = +$('#id_receive_method option:selected').val();
        if (val===1) {
            $('#id_email').prop("novalidation", false);
            $('#id_email').prop("required", true);
            $('#id_email').closest('fieldset').fadeIn('slow');
        }
        else if (val===2) {
            $('#id_email').closest('fieldset').hide();
            $('#id_email').prop("novalidation", true);
            $('#id_email').prop("required", false);

        }
    });
});
