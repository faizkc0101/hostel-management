import publicWidget from '@web/legacy/js/public/public_widget';
import { useService } from '@web/core/utils/hooks';


publicWidget.registry.MyFrontendWidget = publicWidget.Widget.extend({
    selector: '.custom_form',
    events: {
        'change #dob': '_onDobChange',
        'change #country_id': '_onCountryChange'
    },

   init() {
   this.orm = this.bindService("orm");
   },

    _onDobChange: function(e) {

        const dobInput = e.target.value;
        if (dobInput) {
            const dob = new Date(dobInput);
            const today = new Date();
            let age = today.getFullYear() - dob.getFullYear();
            const monthDiff = today.getMonth() - dob.getMonth();
            if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
                age--;
            }
            this.$el.find('#age').val(age);
        } else {
            this.$el.find('#age').val('');
        }
    },


    _onCountryChange: function(e) {
    let country = this.$('#country_id').val();

    let statesCall = this.orm.call(
        "hostel.student",
        "my_python_method",
        [country]
    );

    statesCall.then((states) => {

        this.$('#state_id').empty();
        states.forEach((state) => {
        });
         for (let i = 0; i < states.length; i++) {
          var opt = document.createElement("option");
          document.getElementById("state_id").innerHTML += '<option id="' + i + '">' + states[i] + '</option>';
        }

    })
}

});
