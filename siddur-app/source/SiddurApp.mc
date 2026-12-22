import Toybox.Application;

class SiddurApp extends Application.AppBase {
    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() {
        var home = new HomeView();
        return [home, new HomeDelegate(home)];
    }
}
