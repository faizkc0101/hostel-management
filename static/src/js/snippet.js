import publicWidget from '@web/legacy/js/public/public_widget';
import { useService } from '@web/core/utils/hooks';

publicWidget.registry.Snippet = publicWidget.Widget.extend({

        selector: '.snippet_class',

        start:
        async function () {
//        window.alert('oi')
        this.orm = this.bindService("orm")



            const latestRoomCall = await  this.orm.call(
                "hostel.student",
                "latest_room"
            )
//            console.log(typeof(latestRoomCall))

            let i = 0;
            for (let element of latestRoomCall) {
               console.log(i);

//                console.log(element['id']);
                  if (i<=3){
                                 console.log('ii');

                    this.$("#room_cards_container").append(`
                                    <div class="col-xs-12 col-sm-6 col-md-3">
                                        <a href="/latest/${element['name']}">
                                            <img src="/web/image?model=hostel.room&field=image&id=${element.id}"
                                             class="img-responsive product-img"/>
                                        </a>
                                        <div class="product-info">
                                            <h4>${element['name']}</h4>
                                        </div>
                                    </div>
                    `);
                  }
                    if(i>3){
                                                     console.log('oo');

                     this.$("#room_cards_container_one").append(`
                                     <div class="col-xs-12 col-sm-6 col-md-3">
                                        <a href="/latest/${element['name']}">
                                            <img src="/web/image?model=hostel.room&field=image&id=${element.id}"
                                             class="img-responsive product-img"/>
                                        </a>
                                        <div class="product-info">
                                            <h4>${element['name']}</h4>
                                        </div>
                                    </div>
                    `);
                    }
                  i++;






            }
}

});

