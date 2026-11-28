import "@fontsource/cairo/arabic-800.css";
import "@fontsource/cairo/latin-800.css";
import "@fontsource/ibm-plex-sans-arabic/arabic-400.css";
import "@fontsource/ibm-plex-sans-arabic/arabic-600.css";
import "@fontsource/ibm-plex-sans-arabic/latin-400.css";
import "@fontsource/ibm-plex-sans-arabic/latin-600.css";
import "@fontsource/aref-ruqaa/arabic-700.css";
import { continueRender, delayRender } from "remotion";

// ننتظر تحميل الخطوط قبل تصوير أي إطار حتى لا يظهر خط بديل
const handle = delayRender("Loading fonts");
Promise.all([
  document.fonts.load('800 40px "Cairo"', "عربي"),
  document.fonts.load('400 40px "IBM Plex Sans Arabic"', "عربي"),
  document.fonts.load('600 40px "IBM Plex Sans Arabic"', "عربي"),
  document.fonts.load('700 40px "Aref Ruqaa"', "عربي"),
])
  .then(() => continueRender(handle))
  .catch(() => continueRender(handle));
