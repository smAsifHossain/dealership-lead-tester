window.RESULTS = {
 "sites": [
  {
   "url": "https://www.hendrickhondava.com",
   "host": "www.hendrickhondava.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Akamai bot wall (HTTP 403, title 'Access Denied')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "SUBMITTED_UNCONFIRMED",
     "detail": "The form posted to the dealer (204 from https://www.hendrickcars.com/gtm7x2a/ag/g/c?v=2&tid=G-D88QPVDLZ3&gtm=45g92e6ce1v) but no confirmation text appeared"
    },
    {
     "run": "Run 3: form fixes",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 5: fixes for holdout 1",
     "result": "SUBMITTED_UNCONFIRMED",
     "detail": "The form posted to the dealer (HTTP 200 from /pixall/v2/event) but no confirmation text appeared"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.hendrickcars.com/new/LEXUS/2026-LEXUS-TX-350-0174d709ac18099670a9b7d55e0b58fc.htm",
   "zip": "28212",
   "final": "SUBMITTED_UNCONFIRMED",
   "first": "BLOCKED",
   "note": "The request recorded as a dealer form post (/pixall/v2/event) was later identified as a tracking beacon. The current rules classify it as tracking, so the honest reading is: submitted, no confirmation seen.",
   "summary": "Submitted, but no confirmation appeared"
  },
  {
   "url": "https://www.galpinhonda.com",
   "host": "www.galpinhonda.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Cloudflare bot wall (HTTP 403, title 'Just a moment...')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "SUBMITTED_UNCONFIRMED",
     "detail": "The form posted to the dealer (HTTP 200 from /element/log) but no confirmation text appeared"
    },
    {
     "run": "Run 3: form fixes",
     "result": "SUBMITTED_UNCONFIRMED",
     "detail": "The submit was triggered but no request reached a form handler and no confirmation appeared (only analytics requests were sent)"
    }
   ],
   "platform": "Jazel",
   "vehicle_url": "https://www.galpinhonda.com/vehicle/2HGFE2F28VH509726/2027--Honda--Civic_Sedan--Mission_Hills--CA/",
   "zip": "91340",
   "final": "SUBMITTED_UNCONFIRMED",
   "first": "BLOCKED"
  },
  {
   "url": "https://www.folsomlakehonda.com",
   "host": "www.folsomlakehonda.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Cloudflare bot wall (HTTP 403, title 'Just a moment...')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "CONFIRMED",
     "detail": "Thank you!"
    }
   ],
   "platform": "Dealer eProcess",
   "vehicle_url": "https://www.folsomlakehonda.com/auto/new-2026-honda-ridgeline-black-edition/115890488/",
   "zip": "95742",
   "final": "CONFIRMED",
   "first": "BLOCKED",
   "shot": "assets/shots/www.folsomlakehonda.com.jpg"
  },
  {
   "url": "https://www.hondaoffortworth.com",
   "host": "www.hondaoffortworth.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Akamai bot wall (HTTP 403, title 'Access Denied')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "BLOCKED",
     "detail": "A CAPTCHA challenge appeared after submit (the tool does not solve CAPTCHAs)"
    },
    {
     "run": "Run 3: form fixes",
     "result": "REJECTED",
     "detail": "Validation error: That email address is already in use. Please sign in or choose another email."
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.hondaoffortworth.com/new/Honda/2027-Honda-Civic-3c20b344ac1818ab06a348db6bef37a7.htm",
   "zip": "76116",
   "final": "REJECTED",
   "first": "BLOCKED"
  },
  {
   "url": "https://www.autoparkhonda.com",
   "host": "www.autoparkhonda.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Akamai bot wall (HTTP 403, title 'Access Denied')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "BLOCKED",
     "detail": "Akamai bot wall (HTTP 200, title 'Access Denied')"
    },
    {
     "run": "Run 3: form fixes",
     "result": "BLOCKED",
     "detail": "Akamai bot wall (HTTP 200, title 'Access Denied')"
    }
   ],
   "final": "BLOCKED",
   "first": "BLOCKED",
   "platform": "Other"
  },
  {
   "url": "https://www.showcasehonda.com",
   "host": "www.showcasehonda.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Akamai bot wall (HTTP 403, title 'Access Denied')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "BLOCKED",
     "detail": "A CAPTCHA challenge appeared after submit (the tool does not solve CAPTCHAs)"
    },
    {
     "run": "Run 3: form fixes",
     "result": "REJECTED",
     "detail": "Validation error: That email address is already in use. Please sign in or choose another email."
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.showcasehonda.com/new/Honda/2027-Honda-Civic-493f48deac18448d75f65ca831915bee.htm",
   "zip": "85014",
   "final": "REJECTED",
   "first": "BLOCKED"
  },
  {
   "url": "https://www.gardenstatehonda.com",
   "host": "www.gardenstatehonda.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "SUBMITTED_UNCONFIRMED",
     "detail": "The form posted (HTTP 200 from /collect) but no confirmation text appeared"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "CONFIRMED",
     "detail": "An experienced Internet Manager will contact you shortly"
    }
   ],
   "platform": "DealerInspire",
   "vehicle_url": "https://www.gardenstatehonda.com/new-Clifton-2026-Honda-Civic-LX-2HGFE2F28TH641771",
   "zip": "07012",
   "final": "CONFIRMED",
   "first": "SUBMITTED_UNCONFIRMED",
   "shot": "assets/shots/www.gardenstatehonda.com.jpg"
  },
  {
   "url": "https://www.fisherhonda.com",
   "host": "www.fisherhonda.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Cloudflare bot wall (HTTP 403, title 'Attention Required! | Cloudflare')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "ERROR",
     "detail": "TypeError: 'NoneType' object is not subscriptable"
    },
    {
     "run": "Run 3: form fixes",
     "result": "CONFIRMED",
     "detail": "Thank-you page /thank-you-for-submitting-your-more-info-and-pricing-option-request/"
    }
   ],
   "platform": "DealerInspire",
   "vehicle_url": "https://www.fisherhonda.com/inventory/new-2027-honda-passport-trailsport-elite-awd-4d-sport-utility-5fnyf9h8xvb010379/",
   "zip": "80303",
   "final": "CONFIRMED",
   "first": "BLOCKED",
   "shot": "assets/shots/www.fisherhonda.com.jpg"
  },
  {
   "url": "https://www.classichondaofmidland.com",
   "host": "www.classichondaofmidland.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "CONFIRMED",
     "detail": "Thank you for your submission. We'll be in touch with you shortly"
    }
   ],
   "vehicle_url": "https://classichondaofmidland.com/for-sale/honda-accord-lx-midland-tx/2026-honda-accord-lx-1hgcy1f29ta021191",
   "zip": "79703",
   "final": "CONFIRMED",
   "first": "NO_FORM",
   "platform": "Other",
   "shot": "assets/shots/www.classichondaofmidland.com.jpg"
  },
  {
   "url": "https://www.delrayhonda.com",
   "host": "www.delrayhonda.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Akamai bot wall (HTTP 403, title 'Access Denied')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "CONFIRMED",
     "detail": "Thank you! We have received your information and a representative will contact you shortly"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.delrayhonda.com/new/Honda/2026-Honda-Civic-38c01889ac1808fcfd0c708fbd25c594.htm",
   "zip": "33483",
   "final": "CONFIRMED",
   "first": "BLOCKED",
   "shot": "assets/shots/www.delrayhonda.com.jpg"
  },
  {
   "url": "https://www.tustintoyota.com",
   "host": "www.tustintoyota.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Cloudflare bot wall (HTTP 403, title 'Attention Required! | Cloudflare')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "CONFIRMED",
     "detail": "Your request has been sent"
    }
   ],
   "platform": "DealerInspire",
   "vehicle_url": "https://www.tustintoyota.com/inventory/new-2027-toyota-corolla-le-front-wheel-drive-le-jtdb4mee1v3055216/",
   "zip": "92782",
   "final": "CONFIRMED",
   "first": "BLOCKED",
   "shot": "assets/shots/www.tustintoyota.com.jpg"
  },
  {
   "url": "https://www.lindsaychevrolet.com",
   "host": "www.lindsaychevrolet.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "SUBMITTED_UNCONFIRMED",
     "detail": "The form posted (HTTP 200 from /505055843994/prod_analytics) but no confirmation text appeared"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "SUBMITTED_UNCONFIRMED",
     "detail": "The form posted to the dealer (HTTP 200 from /api/lead/save/e990b1da-fc6b-4812-bfef-0fad7c5d2) but no confirmation text appeared"
    },
    {
     "run": "Run 3: form fixes",
     "result": "CONFIRMED",
     "detail": "Thank-you page /thankyou.aspx"
    }
   ],
   "platform": "DealerOn",
   "vehicle_url": "https://www.lindsaychevrolet.com/new-Woodbridge-2026-Chevrolet-Colorado-LT-1GCPTCEK6T1118781",
   "zip": "22191",
   "final": "CONFIRMED",
   "first": "SUBMITTED_UNCONFIRMED",
   "shot": "assets/shots/www.lindsaychevrolet.com.jpg"
  },
  {
   "url": "https://www.tirapelliford.com",
   "host": "www.tirapelliford.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "ERROR",
     "detail": "Site unreachable: ERR_CERT_COMMON_NAME_INVALID at https://www.tirapelliford.com/"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "ERROR",
     "detail": "Error: Page.goto: Navigation to \"http://www.tirapelliford.com/\" is interrupted by another navigation to \"chrome-error://chromewebdata/\""
    },
    {
     "run": "Run 3: form fixes",
     "result": "ERROR",
     "detail": "Site unreachable: ERR_HTTP_RESPONSE_CODE_FAILURE at http://tirapelliford.com/"
    }
   ],
   "final": "ERROR",
   "first": "ERROR",
   "platform": "Other"
  },
  {
   "url": "https://www.blackwellford.com",
   "host": "www.blackwellford.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "BLOCKED",
     "detail": "Akamai bot wall (HTTP 403, title 'Access Denied')"
    },
    {
     "run": "Run 2: clean browser mode",
     "result": "CONFIRMED",
     "detail": "Thank you! We have received your information and a representative will contact you shortly"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.blackwellford.com/new/Ford/2026-Ford-Bronco-04fbe384ac18028b91c6a7b66b6db046.htm",
   "zip": "48170",
   "final": "CONFIRMED",
   "first": "BLOCKED",
   "shot": "assets/shots/www.blackwellford.com.jpg"
  },
  {
   "url": "https://www.deansellersford.com",
   "host": "www.deansellersford.com",
   "group": "Initial set",
   "attempts": [
    {
     "run": "Run 1: Playwright defaults",
     "result": "CONFIRMED",
     "detail": "Thank you, your information has been received and a dealer representative will contact you soon!"
    }
   ],
   "platform": "Team Velocity",
   "vehicle_url": "https://www.sellersford.com/viewdetails/new/3fmtk1su5tma30329/2026-ford-mustang-mach-e-sport-utility?type=cash",
   "zip": "48084",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.deansellersford.com.jpg"
  },
  {
   "url": "https://www.phillongkia.com",
   "host": "www.phillongkia.com",
   "group": "Holdout 1",
   "attempts": [
    {
     "run": "Holdout 1 (first run)",
     "result": "REJECTED",
     "detail": "Validation error: fields marked invalid: ['comments']"
    },
    {
     "run": "Run 5: fixes for holdout 1",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 7: Dealer.com retries",
     "result": "REJECTED",
     "detail": "Validation error: fields marked invalid: ['comments']"
    },
    {
     "run": "Run 9: final retries",
     "result": "SUBMITTED_UNCONFIRMED",
     "detail": "The form posted to the dealer (HTTP 200 from /form/confirm.htm) but no confirmation text appeared"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.phillongkia.com/new/Kia/2026-Kia-Seltos-d468a54dac185585f390652ae5d74789.htm",
   "zip": "80905",
   "final": "SUBMITTED_UNCONFIRMED",
   "first": "REJECTED"
  },
  {
   "url": "https://www.cioccafordofyork.com",
   "host": "www.cioccafordofyork.com",
   "group": "Holdout 1",
   "attempts": [
    {
     "run": "Holdout 1 (first run)",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 5: fixes for holdout 1",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 7: Dealer.com retries",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 9: final retries",
     "result": "CONFIRMED",
     "detail": "We have received your information and a representative will contact you shortly"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.cioccafordofyork.com/new/Ford/2026-Ford-Super-Duty--baa9b3dbac1859b9e07493c6d12f8132.htm?priorityType=spv",
   "zip": "17402",
   "final": "CONFIRMED",
   "first": "NO_FORM",
   "shot": "assets/shots/www.cioccafordofyork.com.jpg"
  },
  {
   "url": "https://www.suntrupfordkirkwood.com",
   "host": "www.suntrupfordkirkwood.com",
   "group": "Holdout 1",
   "attempts": [
    {
     "run": "Holdout 1 (first run)",
     "result": "CONFIRMED",
     "detail": "An experienced Internet Manager will contact you shortly"
    }
   ],
   "platform": "DealerOn",
   "vehicle_url": "https://www.suntrupfordkirkwood.com/new-Kirkwood-2025-Ford-Mustang-RTR+810+HP-1FA6P8CF2S5400545",
   "zip": "63122",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.suntrupfordkirkwood.com.jpg"
  },
  {
   "url": "https://www.fordofclermont.com",
   "host": "www.fordofclermont.com",
   "group": "Holdout 1",
   "attempts": [
    {
     "run": "Holdout 1 (first run)",
     "result": "CONFIRMED",
     "detail": "Thank You For Your Interest"
    }
   ],
   "platform": "DealerInspire",
   "vehicle_url": "https://www.fordofclermont.com/inventory/new-2026-ford-bronco-sport-big-bend%c2%ae-4x4-5-door-suv-suv-crossovers-3fmcr9bn8trf27543/",
   "zip": "34711",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.fordofclermont.com.jpg"
  },
  {
   "url": "https://www.wildehonda.com",
   "host": "www.wildehonda.com",
   "group": "Holdout 1",
   "attempts": [
    {
     "run": "Holdout 1 (first run)",
     "result": "CONFIRMED",
     "detail": "We have received your information and a representative will contact you shortly"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.wildehonda.com/new/Honda/2027-Honda-CR-V-for-sale-milwaukee-wisconsin-a97f7af4ac185aa9f4b085a3a2638064.htm?priorityType=spv",
   "zip": "53186",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.wildehonda.com.jpg"
  },
  {
   "url": "https://www.napletonkia.com",
   "host": "www.napletonkia.com",
   "group": "Holdout 1",
   "attempts": [
    {
     "run": "Holdout 1 (first run)",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 5: fixes for holdout 1",
     "result": "CONFIRMED",
     "detail": "We have received your information and a representative will contact you shortly"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.napletonkia.com/new/Kia/2027-Kia-K4-15aaa9f5ac18397944d540f2a09f92fd.htm",
   "zip": "60126",
   "final": "CONFIRMED",
   "first": "NO_FORM",
   "shot": "assets/shots/www.napletonkia.com.jpg"
  },
  {
   "url": "https://www.bobutterkia.com",
   "host": "www.bobutterkia.com",
   "group": "Holdout 1",
   "attempts": [
    {
     "run": "Holdout 1 (first run)",
     "result": "REJECTED",
     "detail": "Validation error: Do You Have A Trade? * Yes No This field is required. | This field is required."
    },
    {
     "run": "Run 5: fixes for holdout 1",
     "result": "CONFIRMED",
     "detail": "Thank you for your message!"
    }
   ],
   "vehicle_url": "https://www.bobutterkia.com/vehicles/2026-kia-sorento-hybrid-x-line-sx-prestige-kts6454-kndrkdjg2t5500141",
   "zip": "75090",
   "final": "CONFIRMED",
   "first": "REJECTED",
   "platform": "Other",
   "shot": "assets/shots/www.bobutterkia.com.jpg"
  },
  {
   "url": "https://www.lonestar-chevrolet.com",
   "host": "www.lonestar-chevrolet.com",
   "group": "Holdout 2",
   "attempts": [
    {
     "run": "Holdout 2 (first run)",
     "result": "CONFIRMED",
     "detail": "Thank you! We have received your information and a representative will contact you shortly"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.lonestarchevrolet.com/new/Chevrolet/2026-Chevrolet-Silverado-1500-1bc587d0ac181fb201976db0566570f5.htm",
   "zip": "77065",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.lonestar-chevrolet.com.jpg"
  },
  {
   "url": "https://www.davischevrolet.com",
   "host": "www.davischevrolet.com",
   "group": "Holdout 2",
   "attempts": [
    {
     "run": "Holdout 2 (first run)",
     "result": "CONFIRMED",
     "detail": "An Experienced Internet Manager Will Contact You Shortly"
    }
   ],
   "platform": "DealerOn",
   "vehicle_url": "https://www.davischevrolet.com/new-Houston-2025-Chevrolet-Silverado+1500-High+Country-1GCUKJE89SZ259438",
   "zip": "77054",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.davischevrolet.com.jpg"
  },
  {
   "url": "https://www.greenwayhyundaiorlando.com",
   "host": "www.greenwayhyundaiorlando.com",
   "group": "Holdout 2",
   "attempts": [
    {
     "run": "Holdout 2 (first run)",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 7: Dealer.com retries",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    },
    {
     "run": "Run 9: final retries",
     "result": "NO_FORM",
     "detail": "No usable inquiry form found on the vehicle page"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.greenwayhyundaiorlando.com/inventory/new-2026-hyundai-elantra-se-fwd-4dr-car-kmhll4dg1tu330614/",
   "zip": "32808",
   "final": "NO_FORM",
   "first": "NO_FORM"
  },
  {
   "url": "https://www.keatinghonda.com",
   "host": "www.keatinghonda.com",
   "group": "Holdout 2",
   "attempts": [
    {
     "run": "Holdout 2 (first run)",
     "result": "CONFIRMED",
     "detail": "Thank you, test!!! (redirected to /thank-you/)"
    }
   ],
   "platform": "Dealer eProcess",
   "vehicle_url": "https://www.keatinghonda.com/auto/new-2026-honda-civic-lx/124966338/",
   "zip": "77301",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.keatinghonda.com.jpg"
  },
  {
   "url": "https://www.brunswicktoyota.com",
   "host": "www.brunswicktoyota.com",
   "group": "Holdout 2",
   "attempts": [
    {
     "run": "Holdout 2 (first run)",
     "result": "CONFIRMED",
     "detail": "A I-95 Toyota of Brunswick team member will be in touch with you shortly"
    }
   ],
   "vehicle_url": "https://www.i95toyota.com/vehicle/New/2026/Toyota/Sequoia/7SVAAABAXTX109855/",
   "zip": "31525",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "platform": "Other",
   "shot": "assets/shots/www.brunswicktoyota.com.jpg"
  },
  {
   "url": "https://www.pattypeckhonda.com",
   "host": "www.pattypeckhonda.com",
   "group": "Holdout 3",
   "attempts": [
    {
     "run": "Holdout 3 (first run)",
     "result": "CONFIRMED",
     "detail": "Thank You For Submitting Your Pricing Request"
    }
   ],
   "platform": "DealerInspire",
   "vehicle_url": "https://www.pattypeckhonda.com/inventory/new-2027-honda-civic-sedan-lx-fwd-4dr-car-2hgfe2f27vh510009/",
   "zip": "39157",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.pattypeckhonda.com.jpg"
  },
  {
   "url": "https://www.bergerchevy.com",
   "host": "www.bergerchevy.com",
   "group": "Holdout 3",
   "attempts": [
    {
     "run": "Holdout 3 (first run)",
     "result": "CONFIRMED",
     "detail": "Thank You For Your Inquiry"
    }
   ],
   "platform": "DealerInspire",
   "vehicle_url": "https://www.bergerchevy.com/inventory/new-2027-chevrolet-corvette-z06-2lz-rwd-coupe-1g1ye2d38v5600594/",
   "zip": "49512",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.bergerchevy.com.jpg"
  },
  {
   "url": "https://www.toyotaofnorthcharlotte.com",
   "host": "www.toyotaofnorthcharlotte.com",
   "group": "Holdout 3",
   "attempts": [
    {
     "run": "Holdout 3 (first run)",
     "result": "CONFIRMED",
     "detail": "Thank-you page /thank-you-for-your-interest/ Thank You For Your Interest"
    }
   ],
   "platform": "Dealer.com",
   "vehicle_url": "https://www.toyotaofnorthcharlotte.com/inventory/new-2026-toyota-corolla-le-fwd-4d-sedan-5yfb4mde4tp499535/",
   "zip": "28078",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.toyotaofnorthcharlotte.com.jpg"
  },
  {
   "url": "https://www.auburnhonda.com",
   "host": "www.auburnhonda.com",
   "group": "Holdout 3",
   "attempts": [
    {
     "run": "Holdout 3 (first run)",
     "result": "CONFIRMED",
     "detail": "Thank-you page /thank-you-for-your-interest/"
    }
   ],
   "platform": "DealerInspire",
   "vehicle_url": "https://www.auburnhonda.com/inventory/new-2025-honda-civic-sport-fwd-4d-sedan-2hgfe2f53sh522115/",
   "zip": "95603",
   "final": "CONFIRMED",
   "first": "CONFIRMED",
   "shot": "assets/shots/www.auburnhonda.com.jpg"
  }
 ],
 "diagnose": [
  {
   "site": "delrayhonda.com",
   "rows": [
    {
     "how": "plain HTTP, python-urllib UA",
     "status": 403,
     "webdriver": null,
     "verdict": "BLOCKED (Akamai)"
    },
    {
     "how": "plain HTTP, desktop Chrome UA",
     "status": 403,
     "webdriver": null,
     "verdict": "BLOCKED (Akamai)"
    },
    {
     "how": "browser: baseline",
     "status": 403,
     "webdriver": true,
     "verdict": "BLOCKED (Akamai)"
    },
    {
     "how": "browser: clean",
     "status": 200,
     "webdriver": false,
     "verdict": "OK"
    },
    {
     "how": "browser: headed",
     "status": 200,
     "webdriver": false,
     "verdict": "OK"
    }
   ]
  },
  {
   "site": "fisherhonda.com",
   "rows": [
    {
     "how": "plain HTTP, python-urllib UA",
     "status": 403,
     "webdriver": null,
     "verdict": "BLOCKED (Cloudflare)"
    },
    {
     "how": "plain HTTP, desktop Chrome UA",
     "status": 403,
     "webdriver": null,
     "verdict": "BLOCKED (HTTP 403)"
    },
    {
     "how": "browser: baseline",
     "status": 403,
     "webdriver": true,
     "verdict": "BLOCKED (Cloudflare)"
    },
    {
     "how": "browser: clean",
     "status": 200,
     "webdriver": false,
     "verdict": "OK"
    },
    {
     "how": "browser: headed",
     "status": 200,
     "webdriver": false,
     "verdict": "OK"
    }
   ]
  },
  {
   "site": "galpinhonda.com",
   "rows": [
    {
     "how": "plain HTTP, python-urllib UA",
     "status": 403,
     "webdriver": null,
     "verdict": "BLOCKED (HTTP 403)"
    },
    {
     "how": "plain HTTP, desktop Chrome UA",
     "status": 403,
     "webdriver": null,
     "verdict": "BLOCKED (HTTP 403)"
    },
    {
     "how": "browser: baseline",
     "status": 403,
     "webdriver": true,
     "verdict": "BLOCKED (Cloudflare)"
    },
    {
     "how": "browser: clean",
     "status": 200,
     "webdriver": false,
     "verdict": "OK"
    },
    {
     "how": "browser: headed",
     "status": 200,
     "webdriver": false,
     "verdict": "OK"
    }
   ]
  },
  {
   "site": "autoparkhonda.com",
   "rows": [
    {
     "how": "plain HTTP, python-urllib UA",
     "status": 403,
     "webdriver": null,
     "verdict": "BLOCKED (Akamai)"
    },
    {
     "how": "plain HTTP, desktop Chrome UA",
     "status": 403,
     "webdriver": null,
     "verdict": "BLOCKED (Akamai)"
    },
    {
     "how": "browser: baseline",
     "status": 403,
     "webdriver": true,
     "verdict": "BLOCKED (Akamai)"
    },
    {
     "how": "browser: clean",
     "status": null,
     "webdriver": null,
     "verdict": "error: Error: Page.evaluate: Execution context was destroyed, most likely because of a navigat"
    },
    {
     "how": "browser: headed",
     "status": 200,
     "webdriver": false,
     "verdict": "BLOCKED (Akamai)"
    }
   ]
  }
 ]
};
