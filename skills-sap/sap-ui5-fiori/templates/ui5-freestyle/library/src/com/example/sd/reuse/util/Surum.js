sap.ui.define([
	"sap/ui/core/Lib"
], function (Lib) {
	"use strict";

	/**
	 * Kütüphane sürüm damgası (yayın/önbellek doğrulaması): her kütüphane sürümünde güncellenir; git etiketi `ui-lib-<SURUM>`.
	 */
	var Surum = {
		SURUM: "1.1.0",

		getSurum: function () {
			return Surum.SURUM;
		},

		/** Kütüphane mesaj paketinden metin (messagebundle*.properties). */
		getMetin: function (sAnahtar, aArgs) {
			return Lib.getResourceBundleFor("com.example.sd.reuse").getText(sAnahtar, aArgs);
		}
	};

	return Surum;
});
