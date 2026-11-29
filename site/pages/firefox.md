# Firefox

Download from [www.mozilla.org/firefox](http://www.mozilla.org/firefox).

Right-click > Take Screenshot.

Force reader view by prefixing URL with `about:reader?url=`

## Tips

* Delete form field history:
    1. Click or tab to the (empty) input field.
    1. Highlight an entry in the drop-down list with Up or Down key.
    1. Press the Delete key (on Mac: Shift+Delete) to delete the highlighted entry.

## Add-ons

1. [Activate Reader View](https://addons.mozilla.org/en-GB/firefox/addon/activate-reader-view/):
Hide fluff on webpages.
1. [Adblock Plus](https://addons.mozilla.org/en-US/firefox/addon/adblock-plus/):
Adblocker.
1. [CacheToggle](https://addons.mozilla.org/en-US/firefox/addon/cachetoggle/):
Disable (and optionally clear) the browser cache.
1. [ColorZilla](http://www.colorzilla.com/firefox/):
Advanced Eyedropper, Color Picker, Palette Viewer, etc.
1. [Firesizer](https://addons.mozilla.org/en-us/firefox/addon/firesizer/):
Set window to specific size.
1. [Foxclocks](https://addons.mozilla.org/en-US/firefox/addon/foxclocks/):
Times around the world in Status Bar.
1. [React Developer Tools](https://addons.mozilla.org/en-US/firefox/addon/react-devtools/):
Javascript React tools.
1. [Redux Developer Tools](https://addons.mozilla.org/en-US/firefox/addon/remotedev/):
Javascript Redux tools.
1. [Selenium IDE](http://seleniumhq.org/download/):
Record-and-playback of interactions with the browser.
1. [Stylus](https://addons.mozilla.org/en-GB/firefox/addon/styl-us/):
Apply themes to websites. (try [Solarized Dark Everywhere](https://userstyles.org/styles/98305/solarized-dark-everywhere))
1. [uBlock Origin](https://addons.mozilla.org/en-US/firefox/addon/ublock-origin):
Blocks ads, trackers and malware sites.


## Configuration

* Disable Pocket: `about:config` > `extensions.pocket.enabled` > Change to `false`.
* Open links in same Tab/Window: `about:config` > `browser.link.open_newwindow` > Change value to 1.
* Enable spell checking: `about:config` > `layout.spellcheckDefault` > Change value to 2
* Deactivate New Tab: Change *New tabs* to Blank Page in settings.
* Enable adding of search engines: `about:config > browser.urlbar.update2.engineAliasRefresh > +`  
Then in `Settings > Search shortcuts` an `Add` button appears.  
Add Google Web with URL `https://www.google.com/search?q=%s&udm=14` and make it the default.

## AwesomeBar/Google Wildcards

Use one of these wildcards (delimited by a space) in the Firefox AwesomeBar to filter the results.

1. **#** Returns results that match the text in the title.
2. **@** Returns results that match the text in the URL.
3. ***** Returns only results that are from the bookmarks.
4. **^** Returns only results that are from the browser's history.
5. **+** Returns only results that have been tagged.