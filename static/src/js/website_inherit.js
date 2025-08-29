import publicWidget from '@web/legacy/js/public/public_widget';
import { useService } from '@web/core/utils/hooks';

publicWidget.registry.BomCall = publicWidget.Widget.extend({

        selector: '.some',

        start:
            async function () {
                this.orm = this.bindService("orm")
                var name = $('#product_details h1').text();
                const bomCall = await  this.orm.call(
                        "res.config.settings",
                        "custom_orm_call_returning",
                        [name]
                        );

               if (bomCall === undefined) {
                    console.log("myVar is undefined");
               }else{
                    console.log(bomCall)
                    for (let bo of bomCall) {
                    console.log(bo)
                       $(".some1").append(`
                       <div>
                         <span style="width: 2.63in; font-size: 11px;" > ${bo['display_name']}</span>
                                    <span style="width: 2.63in; font-size: 11px;">Qty</span>
                                    <span style="width: 3.63in; font-size: 12px;">${bo['product_qty']}</span>
                       </div>`)
                    }
                    name = ''
                   }
                   }
});

