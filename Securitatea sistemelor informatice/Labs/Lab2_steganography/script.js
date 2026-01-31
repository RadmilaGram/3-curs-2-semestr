// --------------------- p5.js настройки ---------------------
// setup вызывается один раз при запуске
// noloop для того чтобы не запустить бесконечнный цикл перерисовки canvas
function setup() {
  noLoop();
}
// отрисовка анимации для совместимости
function draw() {
  noLoop();
}

// --------------------- Общие переменные ---------------------
let encodebtn = document.getElementById("encodebtn");
// поле выбора изображения для кодирования
let encodeimage1fileinput = document.getElementById("encodeimage1");
// поле ввода скрытого текста
let secretTextField = document.getElementById("secretText");
// поле пароля (если задан)
let encodePasswordField = document.getElementById("encodePassword");
// для дешифрации
let decodebtn = document.getElementById("decodebtn");
let decodeimageFileInput = document.getElementById("decodeimage");
let decodePasswordField = document.getElementById("decodePassword");
// вывод результата
let outputTextField = document.getElementById("outputText");
// блок, в котором выводится результат (по умолчанию скрыт)
let outputCard = document.getElementById("outputCard");

// Префикс для проверки, добавляемый в начало закодированного сообщения, чтобы при декодировании понять
// что это наше сообщение, иначе ошибочно можно декодировать мусорил чужие данные
const HEADER_TEXT = "STEGO:";

// --------------------- Выбор каналов ---------------------
// Возвращает массив выбранных каналов по имени чекбоксов (например, "encodeChannels" или "decodeChannels")
function getSelectedChannels(checkboxName) {
  // querySelectorAll(...) — метод, который ищет все элементы, соответствующие CSS-селектору в скобках
  let checkboxes = document.querySelectorAll(
    // ищем элементы input, и фильтруем по атрибуту name, чтобы найти только нужные чекбоксы
    `input[name="${checkboxName}"]:checked` // checked - псевдо класс, озночающий только выбранные
  );
  // создаем переменную для хранения каналов
  let channels = [];
  // извлекаем значения каналов и преобразовываем в число и возвращаем массив каналов
  checkboxes.forEach((cb) => {
    channels.push(parseInt(cb.value));
  });
  return channels;
}

// --------------------- Преобразование текста в двоичный вид ---------------------
//TextEncoder-используется для того то перевести строку в батый в формате utf-8
function textToBinary(text) {
  let encoder = new TextEncoder();
  // кодиоуем строку в массив байтов
  let bytes = encoder.encode(text);
  // готовим пустую строку для бинаркого кода
  let binary = "";
  // перебираем каждый бит в массиве. от 0 до конца массива
  for (let i = 0; i < bytes.length; i++) {
    // текущий байт превращается в строку из нудей и единиц и потом дополняется бинарную строку слева до 8 символов
    binary += bytes[i].toString(2).padStart(8, "0");
  }
  return binary;
}

// Двоичная строка -> текст
function binaryToText(binary) {
  let bytes = [];
  // мы идем по строке кусками по 8 бит(1байт) за один раз
  for (let i = 0; i < binary.length; i += 8) {
    // берет подстроку из 8 символов от i до i+7 binary[] binary [7]
    let byte = binary.substring(i, i + 8);
    //push добаляет число в конце массива
    bytes.push(parseInt(byte, 2));
  }
  let decoder = new TextDecoder();
  return decoder.decode(new Uint8Array(bytes));
}

// --------------------- Шифрование/Дешифрование с AES ---------------------
function encryptAES(plainText, password) {
  // Шифрует plainText с использованием password
  // используем tostring для того чтобы преобразоввать объект в читаемую строку в формате base64
  return CryptoJS.AES.encrypt(plainText, password).toString();
}

function decryptAES(cipherText, password) {
  let bytes = CryptoJS.AES.decrypt(cipherText, password);
  return bytes.toString(CryptoJS.enc.Utf8);
}

// --------------------- Кодирование с выбранными каналами ---------------------
// Записываем в изображение битовую строку finalBinary, которая состоит из 32 бит длины сообщения + само сообщение
function encodeMessageMultiChannel(img, finalBinary, selectedChannels) {
  img.loadPixels(); //RGBA
  let capacity = img.width * img.height * selectedChannels.length;
  if (finalBinary.length > capacity) {
    alert(
      "Сообщение слишком длинное для данного изображения с выбранными каналами!"
    );
    return false;
  }
  let bitIndex = 0;
  //основной цикл по пикселям
  for (
    let i = 0;
    i < img.width * img.height && bitIndex < finalBinary.length;
    i++
  ) {
    // влоденный цикл по каналам
    // проходим по всем выбранным каналам внутри текущего пикселя
    // Например, если выбраны [0, 2], то встраиваем в красный и синий
    for (
      let ch = 0;
      ch < selectedChannels.length && bitIndex < finalBinary.length;
      ch++
    ) {
      let channelIndex = selectedChannels[ch];
      let pixelIndex = i * 4 + channelIndex; //потому что каждый пиксель содержит 4 значения
      // currentVal — текущее значение канала (0...255)
      let currentVal = img.pixels[pixelIndex];
      let bit = finalBinary[bitIndex];
      // мы встраиваем биты (0 или 1) в изображение, не нарушая его визуально и для этого используем младший бит
      if (bit === "1") {
        if (currentVal % 2 === 0)
          img.pixels[pixelIndex] =
            currentVal === 255 ? currentVal - 1 : currentVal + 1;
      } else {
        if (currentVal % 2 !== 0)
          img.pixels[pixelIndex] =
            currentVal === 0 ? currentVal + 1 : currentVal - 1;
      }
      // Переходим к следующему биту сообщения
      bitIndex++;
    }
  }
  // Сохраняем изменения в изображении после модификации pixels и завершаем обработку изоб
  img.updatePixels();
  return true;
}

// --------------------- Декодирование с выбранными каналами ---------------------
// Функция читает заш сооб в битах из изоб по заданным каналам и возвращает строку из bitcount бит начиная с позиции 0
// bitcount это склдбко битов нужно извлечь
function decodeBinaryFromImage(img, bitCount, selectedChannels, offset = 0) {
  // загружаем содержимое изображения в массив
  img.loadPixels();
  // считаем максимум возможных бит
  let totalBits = img.width * img.height * selectedChannels.length;
  // если хочет прочитать больше битов чем может в изображении то выдаем ошибку
  if (offset + bitCount > totalBits) {
    alert(
      "Запрашиваемое количество бит превышает вместимость изображения для выбранных каналов!"
    );
    return "";
  }
  // собираем все биты каждый лсб младший бит из нужных каналов
  let allBits = "";
  // идем по каждому пикселю в*х штук
  for (let i = 0; i < img.width * img.height; i++) {
    // проходимся по всем выбранным каналам
    for (let ch = 0; ch < selectedChannels.length; ch++) {
      // складываем каждый пиксель и смещение 0R 1G 2B 3A
      let pixelIndex = i * 4 + selectedChannels[ch];
      // img.pixels ОДНОМЕРНЫЙ МАССИВ ЗНАЧЕНИЙ ЦВЕТА ОТ НУЛЯ ДО 255
      // currentVal-значение яркости конкретного цветового канала пикселя напрмиер красный равен 137
      let currentVal = img.pixels[pixelIndex];
      allBits += currentVal % 2 === 1 ? "1" : "0";
    }
  }
  // вырезаем конечную позицию не включая ее от офсет до офсет + биткаунт это ровно биткаунт символов
  return allBits.substring(offset, offset + bitCount);
  // вернет символы с позиции офсет например 3 до 9 включительно
}

// Функция для декодирования сообщения:
// Сначала считываем первые 32 бита (длина сообщения), затем само сообщение.
function decodeMessageMultiChannel(img, selectedChannels) {
  // Читаем первые 32 бита для длины
  // декодбайнерифром... возвращает строку битов
  let lengthBits = decodeBinaryFromImage(img, 32, selectedChannels, 0);
  // в  десятичное
  let messageBitLength = parseInt(lengthBits, 2); //2 - в двоичной
  // если не число или <= 0
  if (isNaN(messageBitLength) || messageBitLength <= 0) {
    alert("Не удалось прочитать длину сообщения.");
    return "";
  }
  // Считываем сообщение начиная с 33-го бита так как 32 были заняты под длину
  // извлекаем основное сообщение в виде строки битов
  let messageBits = decodeBinaryFromImage(
    img,
    messageBitLength,
    selectedChannels,
    32
  );
  return binaryToText(messageBits);
}

// --------------------- Скачивание изображения ---------------------
function downloadEncodedImage(img, filename) {
  let link = document.createElement("a"); //элемент а хтмл - невидимая ссылка, по которой мы кликнем, чтобы скачать файл
  //  img.canvas — доступ к canvas-элементу, который хранит изображение
  let dataURL = img.canvas.toDataURL(); //.toDataURL() — превращает изображение в строку Base64, представляющую PNG.
  link.href = dataURL; //станавливаем href для ссылки: это и будет наше изображение в формате base64
  //при нажатии на ссылку, скачать файл с указанным именем
  link.download = filename;
  //добавляем созданную ссылку в DOM (на веб-страницу), чтобы можно было кликнуть
  //  appendChild(...)-добавляем на страницу элемент допустим в бади
  document.body.appendChild(link);
  //клик по ссылке и начинается загрузка файла
  link.click();
  document.body.removeChild(link); //удаляем ссылку из DOM, чтобы она не оставалась на странице
}

// --------------------- Обработчик Encode ---------------------
let encodeInProgress = false; //еще не началось кодирование, нужно для предотвращения двойного запуска
// назанчем обработчик собтытия на кнопку encobetn и при нажатии запускается функция
encodebtn.addEventListener("click", () => {
  if (encodeInProgress) return; //елси тру то уэе выполяется и второй раз не запускаем и пока старый процесс не завершен не даем начать новый
  encodeInProgress = true; // кодирование началось
  encodebtn.classList.add("disabled"); //добавляем к кнопке недоступность для того чтобы пользователь видел
  // encodeimage1fileinput — это <input type="file">, через который выбирается изображение
  // .files — специальное свойство <input type="file">, которое содержит список выбранных файлов
  // ничего не выбрано — это будет либо null, либо пустой список []
  if (!encodeimage1fileinput.files || !encodeimage1fileinput.files[0]) {
    //Если не выбрано ни одного файла или список файлов вообще недоступен — вывести ошибку
    //если фацлов нет- тру или существует ли 1-ый файл. если его нет то undefined и будет тру
    alert("Выберите изображение для кодирования!");
    encodebtn.classList.remove("disabled");
    encodeInProgress = false;
    return;
  }
  // secretTextField — переменная, содержащая HTML-элемент <input> или <textarea> с текстом, который нужно зашифровать
  // .value — получает текущее значение из текстового поля, введённое пользователем
  let secretText = secretTextField.value || ""; //Если .value пустое (null, undefined, пустая строка), то подставляется "" — пустая строка
  //  encodePasswordField — переменная с <input> полем, где пользователь может ввести пароль для шифрования
  // .trim() — убирает пробелы в начале и в конце строки
  let password = encodePasswordField.value.trim();

  // Если пароль задан, шифруем сообщение
  if (password) {
    //HEADER_TEXT - строка "STEGO:" (или другая метка), добавляется в начало.
    secretText = HEADER_TEXT + encryptAES(secretText, password);
  } else {
    secretText = HEADER_TEXT + secretText; //если пароль не введён ничего не шифруем но всё равно добавляем заголовок, чтобы при дешиф понять что сообщениенаше а не случайные биты
  }

  // Преобразуем сообщение в бинарную строку
  let binaryMessage = textToBinary(secretText);
  // Формируем 32-битное представление длины (число бит в binaryMessage)
  let lengthBinary = binaryMessage.length.toString(2).padStart(32, "0"); //.padstart(32,0) делает строку длиной ровно 32 символа добавляя нули в начало
  // Итоговая строка, которая будет закодирована: 32 бита длины + сообщение
  let finalBinary = lengthBinary + binaryMessage;

  loadImage(
    // функция библиотеки p5.js, которая загружает изображение
    //encodeimage1fileinput.files[0] — первый файл, выбранный пользователем в <input type="file">
    URL.createObjectURL(encodeimage1fileinput.files[0]), //URL.createObjectURL(...) — создаёт временную ссылку на локальный файл/ превращает файл в ссылку вида blob:http://..., с которой p5 может работать.
    (loadedImg) => {
      let cnv = createCanvas(loadedImg.width, loadedImg.height);
      cnv.parent("canvasbox"); //"canvasbox" — id блока на странице (<div id="canvasbox">...</div>
      image(loadedImg, 0, 0); //координаты (левый верхний угол холста)

      // Создаём копию изображения для кодирования
      // создаётся копия по размерам, но пока пустая
      //полностью копируем loadedImg в encodedImage
      let encodedImage = createImage(loadedImg.width, loadedImg.height);
      encodedImage.copy(
        //copy(srcImg, sx, sy, sw, sh, dx, dy, dw, dh) копирует прямоугольную область из одного изображения в другое
        loadedImg,
        0, //x
        //начала обрезки в оригинале
        0, //y
        loadedImg.width,
        loadedImg.height,
        0, //x
        // в целевом изображении (куда вставить)
        0, //y
        loadedImg.width,
        loadedImg.height
      );

      // Получаем выбранные каналы из чекбоксов
      let selectedChannels = getSelectedChannels("encodeChannels"); //"encodeChannels" — это имя группы чекбоксов (name="encodeChannels"), в HTML
      if (selectedChannels.length === 0) {
        alert("Необходимо выбрать хотя бы один канал для кодирования!");
        encodebtn.classList.remove("disabled");
        encodeInProgress = false; //Сброс флага — кодирование не выполняется
        return;
      }

      //Пример:
      // 100×100 пикселей = 10,000 пикселей
      // 2 канала → 10,000 × 2 = 20,000 битов

      // Проверяем вместимость изображения
      let capacity =
        //максимальное количество битов, которые можно вшить в изображение с учётом выбранных каналов
        //Каждый пиксель может хранить по одному биту в каждом канале (в LSB)
        loadedImg.width * loadedImg.height * selectedChannels.length;
      if (finalBinary.length > capacity) {
        alert(
          "Сообщение слишком длинное для данного изображения с выбранными каналами!"
        );
        encodebtn.classList.remove("disabled");
        encodeInProgress = false;
        return;
      }

      // Кодируем сообщение
      let success = encodeMessageMultiChannel(
        //encodeMessageMultiChannel(...) функция, которая встраивает биты сообщения в изображение по выбранным каналам
        encodedImage,
        finalBinary,
        selectedChannels
      );
      if (!success) {
        encodebtn.classList.remove("disabled");
        encodeInProgress = false;
        return;
      }
      //Если всё успешно то рисуем на канвасе новое изображение с вшитым сообщением
      image(encodedImage, 0, 0);
      downloadEncodedImage(encodedImage, "encoded_image.png");
      encodebtn.classList.remove("disabled");
      encodeInProgress = false;
    }
  );
});

// --------------------- Обработчик Decode ---------------------
let decodeInProgress = false; //декодирование не запущено
decodebtn.addEventListener("click", () => {
  if (decodeInProgress) return;
  decodeInProgress = true;
  decodebtn.classList.add("disabled");
  //выбрано ли изображение для декодирования
  // decodeimageFileInput — поле <input type="file">
  // если ничего не выбрано, условие станет true
  if (!decodeimageFileInput.files || !decodeimageFileInput.files[0]) {
    alert("Выберите изображение для декодирования!");
    decodebtn.classList.remove("disabled");
    decodeInProgress = false;
    return;
  }
  // decodePasswordField — поле <input>, в котором пользователь может ввести пароль
  let password = decodePasswordField.value.trim();
  //URL.createObjectURL(...) — создаёт временную ссылку на файл, чтобы p5.js смог его обработать.
  loadImage(URL.createObjectURL(decodeimageFileInput.files[0]), (img) => {
    let cnv = createCanvas(img.width, img.height);
    //cnv.parent("canvasbox") — вставляем канвас в HTML-элемент с id "canvasbox"
    cnv.parent("canvasbox");
    image(img, 0, 0);

    // Получаем выбранные каналы для декодирования
    let selectedChannels = getSelectedChannels("decodeChannels");
    if (selectedChannels.length === 0) {
      alert("Необходимо выбрать хотя бы один канал для декодирования!");
      decodebtn.classList.remove("disabled");
      decodeInProgress = false;
      return;
    }

    // Декодируем сообщение (автоматически считывая первые 32 бита для длины)
    let decoded = decodeMessageMultiChannel(img, selectedChannels);
    if (!decoded.startsWith(HEADER_TEXT)) {
      alert("Изображение не содержит корректных данных или неверный header!");
      decodebtn.classList.remove("disabled");
      decodeInProgress = false;
      return;
    }
    // Убираем HEADER_TEXT из начала строки и вырезаем часть строки
    decoded = decoded.slice(HEADER_TEXT.length);

    // Если пароль задан, пытаемся расшифровать
    if (password) {
      let decrypted = decryptAES(decoded, password);
      if (!decrypted) {
        alert("Неверный пароль или ошибка дешифрования.");
        decodebtn.classList.remove("disabled");
        decodeInProgress = false;
        return;
      }
      decoded = decrypted;
    }
    //Выводим результат декодирования (и возможно расшифровки) в поле outputTextField
    outputTextField.value = decoded;
    decodebtn.classList.remove("disabled");
    decodeInProgress = false;
  });
});

// --------------------- Переключение вкладок (Output text только для Decode) ---------------------
let decodeTab = document.getElementById("decode-tab");
let encodeTab = document.getElementById("encode-tab");
//Назначаем обработчик события на decodeTab и encode
//"shown.bs.tab" срабатывает, когда вкладка отображается (становится активной)
decodeTab.addEventListener("shown.bs.tab", () => {
  //outputCard — переменная, которая ссылается на блок с результатом (<div id="outputCard">)
  //.style.display = "block" — делаем элемент видимым, возвращаем его в поток документа
  outputCard.style.display = "block";
});
encodeTab.addEventListener("shown.bs.tab", () => {
  outputCard.style.display = "none"; //поточу что не нужен на вкладке вшивание
});
