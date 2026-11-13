function sonuc = renkli_goruntu_matlab(gorsel, renk, cikti, tohum)
% RENKLI_GORUNTU_MATLAB Renkli görüntü için palet optimizasyonu.
%   renkli_goruntu_matlab
%       Paketteki kahve.png görüntüsünü 8 renkle işler.
%   renkli_goruntu_matlab('fotograf.jpg', 16)
%       Kendi görüntünü 16 renkle işler.
%   sonuc = renkli_goruntu_matlab('fotograf.jpg', 8, 'deneme_1', 11);
%       Çıktı klasörünü ve rastgelelik tohumunu belirtir.
%
% Ana fikir: Paletten bir rengi değiştir. Amaç maliyeti azalırsa tut.
% Optimizasyonun bu kısmı aşağıdaki paleti_iyilestir fonksiyonundadır.
% Ek MATLAB araç kutusu gerekmez.

    narginchk(0, 4);
    if nargin < 1 || isempty(gorsel)
        gorsel = fullfile(fileparts(mfilename('fullpath')), 'kahve.png');
    end
    if nargin < 2 || isempty(renk), renk = 8; end
    if nargin < 3 || isempty(cikti), cikti = bos_cikti_adi(); end
    if nargin < 4 || isempty(tohum), tohum = 11; end
    if ~isnumeric(renk) || ~isscalar(renk) || ~ismember(renk, [8 16])
        error('Renk sayısı 8 veya 16 olmalı.');
    end
    if ~isnumeric(tohum) || ~isreal(tohum) || ~isscalar(tohum) || ...
            ~isfinite(tohum) || tohum < 0 || tohum >= 2^32 || fix(tohum) ~= tohum
        error('Tohum 0 ile 2^32-1 arasında bir tam sayı olmalı.');
    end
    gorsel = char(gorsel);
    cikti = char(cikti);
    if exist(gorsel, 'file') ~= 2
        error('Görüntü bulunamadı: %s. Kahve örneği için ZIP dosyasının tamamını çıkar.', gorsel);
    end
    if exist(cikti, 'file') || exist(cikti, 'dir')
        error('Çıktı yolu zaten var: %s. Başka bir klasör adı kullan.', cikti);
    end
    eski_rng = rng;
    rng_koruma = onCleanup(@() rng(eski_rng)); %#ok<NASGU>

    % 1. RGB fotoğrafı ve kenar maskesini hazırla.
    rgb = goruntu_oku(gorsel);
    [h, w, ~] = size(rgb);
    pikseller = reshape(rgb, [], 3);
    lab = rgb_lab(pikseller);
    kenar = kenar_maskesi(reshape(lab, h, w, 3));

    % 2. Başlangıç paleti ve denemelerde kullanılacak aday renkler.
    rng(double(tohum), 'twister');
    n = size(pikseller, 1);
    indeks = randperm(n, min(n, 3072)).';
    if ~any(kenar(indeks)), indeks(end) = find(kenar, 1); end
    ornek_lab = lab(indeks, :);
    ornek_kenar = double(kenar(indeks));
    aday_rgb = unique(pikseller(indeks, :), 'rows');
    if size(aday_rgb, 1) < renk
        error('Örneklenen piksellerde %d renkli palet için yeterli farklı renk yok.', renk);
    end
    if size(aday_rgb, 1) > 768
        aday_rgb = aday_rgb(sort(randperm(size(aday_rgb, 1), 768)), :);
    end
    aday_lab = rgb_lab(aday_rgb);
    esit = ones(numel(indeks), 1) / numel(indeks);
    agir = 0.70 * esit + 0.30 * ornek_kenar / sum(ornek_kenar);

    t = tic;
    merkez = kmeans_ilk(ornek_lab, renk, esit);
    ilk = adaylara_esle(merkez, aday_lab);
    ilk_sure = toc(t);

    % 3. İki arama aynı paletten başlar ve aynı 160 teklifi kullanır.
    t = tic;
    uzaklik = kare_uzaklik(ornek_lab, aday_lab);
    uzaklik_sure = toc(t);
    rng(mod(double(tohum) + 1000 + double(renk), 2^32), 'twister');
    teklifler = [randi(renk, 160, 1), randi(size(aday_rgb, 1), 160, 1)];
    t = tic;
    [palet_esit, iz_esit, kabul_esit] = paleti_iyilestir(ilk, uzaklik, esit, teklifler);
    esit_sure = ilk_sure + uzaklik_sure + toc(t);
    t = tic;
    [palet_kenar, iz_kenar, kabul_kenar] = paleti_iyilestir(ilk, uzaklik, agir, teklifler);
    kenar_sure = ilk_sure + uzaklik_sure + toc(t);

    % Dördüncü yöntem: aynı başlangıçla ağırlıklı K-means.
    t = tic;
    merkez = kmeans_adimlari(ornek_lab, agir, aday_lab(ilk, :));
    palet_agirli_km = adaylara_esle(merkez, aday_lab);
    agir_sure = ilk_sure + toc(t);

    % 4. Paletleri tam görüntüye uygula; genel ve kenar renk farkını ölç.
    adlar = {'kmeans', 'esit_arama', 'kenar_arama', 'kenar_kmeans'};
    paletler = [ilk, palet_esit, palet_kenar, palet_agirli_km];
    sureler = [ilk_sure, esit_sure, kenar_sure, agir_sure];
    kabuller = [0, kabul_esit, kabul_kenar, 0];
    izler = {[], iz_esit, iz_kenar, []};
    yeniler = cell(1, numel(adlar));
    for i = 1:numel(adlar)
        p = paletler(:, i);
        assert(numel(unique(p)) == renk, 'Palet renkleri farklı olmalı.');
        [~, atama] = min(kare_uzaklik(lab, aday_lab(p, :)), [], 2);
        rgb_palet = aday_rgb(p, :);
        yeniler{i} = reshape(rgb_palet(atama, :), h, w, 3);
        fark = renk_farki_de00(lab, aday_lab(p(atama), :));
        assert(all(isfinite(fark)), 'Renk farkı sonlu olmalı.');
        kosular(i) = struct('yontem', adlar{i}, 'renk', renk, 'tohum', tohum, ...
            'de00_genel', mean(fark), 'de00_kenar', mean(fark(kenar)), ...
            'kullanilan_renk', numel(unique(atama)), 'kabul', kabuller(i), ...
            'arama_degerlendirmesi', numel(izler{i}), 'palet_sure_s', sureler(i), ...
            'orneklem_esit_maliyet', maliyet(p, uzaklik, esit), ...
            'orneklem_kenar_maliyet', maliyet(p, uzaklik, agir), ...
            'palet_rgb', rgb_palet); %#ok<AGROW>
    end

    % 5. Sonuçları klasöre kaydet.
    [ok, mesaj] = mkdir(cikti);
    if ~ok, error('Çıktı klasörü oluşturulamadı: %s', mesaj); end
    imwrite(rgb, fullfile(cikti, 'orijinal.png'));
    kenar_gorsel = uint8(255 * double(reshape(kenar, h, w)));
    imwrite(kenar_gorsel, fullfile(cikti, 'kenar_maskesi.png'));
    for i = 1:numel(adlar)
        imwrite(yeniler{i}, fullfile(cikti, [adlar{i}, '.png']));
    end
    gorsel_ozeti(rgb, kenar_gorsel, yeniler, cikti);
    csv_yaz(cikti, kosular, iz_esit, iz_kenar);
    sonuc = struct('klasor', cikti, 'kosular', kosular, ...
        'iz_esit', iz_esit, 'iz_kenar', iz_kenar);

    fprintf('\n%d renk | ortalama CIEDE2000 renk farkı (küçük değer daha iyi)\n', renk);
    fprintf('%-15s %10s %10s %10s\n', 'Yöntem', 'Genel', 'Kenar', 'Kabul');
    for i = 1:numel(kosular)
        s = kosular(i);
        fprintf('%-15s %10.3f %10.3f %10d\n', s.yontem, s.de00_genel, s.de00_kenar, s.kabul);
    end
    fprintf('Çıktı klasörü: %s\n', cikti);
end


function [palet, iz, kabul] = paleti_iyilestir(ilk, uzaklik, agirlik, teklifler)
% OPTİMİZASYON: Renk sayısı sabit. Her adımda yalnız bir renk denenir.
    palet = ilk;
    en_iyi = maliyet(palet, uzaklik, agirlik);
    iz = zeros(size(teklifler, 1) + 1, 1);
    iz(1) = en_iyi;
    kabul = 0;
    for adim = 1:size(teklifler, 1)
        yer = teklifler(adim, 1);
        yeni_renk = teklifler(adim, 2);
        denenen = palet;
        if ~any(palet == yeni_renk)  % Palete aynı rengi ikinci kez ekleme.
            denenen(yer) = yeni_renk;
        end
        hata = maliyet(denenen, uzaklik, agirlik);
        if hata < en_iyi - 1e-10
            palet = denenen;
            en_iyi = hata;
            kabul = kabul + 1;
        end
        iz(adim + 1) = en_iyi;
    end
end


function deger = maliyet(palet, uzaklik, agirlik)
    en_yakin = min(uzaklik(:, palet), [], 2);
    deger = agirlik.' * en_yakin;
end


function klasor = bos_cikti_adi()
    kok = 'matlab_sonuc';
    klasor = kok;
    i = 1;
    while exist(klasor, 'file') || exist(klasor, 'dir')
        i = i + 1;
        klasor = sprintf('%s_%d', kok, i);
    end
end


function rgb = goruntu_oku(yol)
    [ham, harita] = imread(yol);
    if ~isempty(harita)
        ind = double(ham);
        if isinteger(ham) || islogical(ham), ind = ind + 1; end
        ham = reshape(harita(ind(:), :), size(ham, 1), size(ham, 2), 3);
    end
    if islogical(ham)
        rgb = uint8(255 * double(ham));
    elseif isa(ham, 'uint8')
        rgb = ham;
    elseif isinteger(ham)
        rgb = uint8(round(double(ham) * 255 / double(intmax(class(ham)))));
    else
        rgb = uint8(round(255 * min(1, max(0, double(ham)))));
    end
    if size(rgb, 3) == 1, rgb = repmat(rgb, [1 1 3]); end
    if ndims(rgb) ~= 3 || size(rgb, 3) ~= 3
        error('Tek kareli bir RGB görüntü kullan (örneğin bir PNG veya JPEG).');
    end
    [h, w, ~] = size(rgb);
    oran = min(1, 256 / max(h, w));
    if oran < 1
        h2 = max(1, round(h * oran));
        w2 = max(1, round(w * oran));
        ah = lanczos_agirlik(h, h2);
        aw = lanczos_agirlik(w, w2);
        kucuk = zeros(h2, w2, 3, 'uint8');
        for c = 1:3
            kanal = (ah * double(rgb(:, :, c))) * aw.';
            kucuk(:, :, c) = uint8(round(min(255, max(0, kanal))));
        end
        rgb = kucuk;
    end
end


function W = lanczos_agirlik(eski, yeni)
% MATLAB'da imresize gerektirmeyen, kenarlarda yeniden normalize edilen Lanczos-3.
    if eski == yeni, W = speye(eski); return; end
    W = sparse(yeni, eski);
    adim = eski / yeni;
    for j = 1:yeni
        orta = (j - 0.5) * adim + 0.5;
        idx = max(1, ceil(orta - 3*adim)):min(eski, floor(orta + 3*adim));
        x = (idx - orta) / adim;
        a = ones(size(x));
        nz = x ~= 0;
        a(nz) = (sin(pi*x(nz))./(pi*x(nz))) .* (sin(pi*x(nz)/3)./(pi*x(nz)/3));
        W(j, idx) = a / sum(a);
    end
end


function lab = rgb_lab(rgb)
% sRGB -> doğrusal RGB -> XYZ (D65) -> CIELAB.
    x = double(rgb) / 255;
    koyu = x <= 0.04045;
    x(koyu) = x(koyu) / 12.92;
    x(~koyu) = ((x(~koyu) + 0.055) / 1.055).^2.4;
    M = [0.412453 0.357580 0.180423; 0.212671 0.715160 0.072169; 0.019334 0.119193 0.950227];
    xyz = bsxfun(@rdivide, x*M.', [0.95047, 1, 1.08883]);
    yuksek = xyz > 0.008856;
    xyz(yuksek) = xyz(yuksek).^(1/3);
    xyz(~yuksek) = 7.787 * xyz(~yuksek) + 16/116;
    lab = [116*xyz(:, 2)-16, 500*(xyz(:, 1)-xyz(:, 2)), 200*(xyz(:, 2)-xyz(:, 3))];
end


function maske = kenar_maskesi(lab)
    [h, w, ~] = size(lab);
    sobel = [1 0 -1; 2 0 -2; 1 0 -1];
    guc = zeros(h, w);
    for c = 1:3
        x = lab([1, 1:h, h], [1, 1:w, w], c);
        guc = guc + conv2(x, sobel, 'valid').^2 + conv2(x, sobel.', 'valid').^2;
    end
    [~, sira] = sort(guc(:), 'descend');
    secim = sira(1:max(1, ceil(0.10*h*w)));
    maske = false(h*w, 1);
    maske(secim) = guc(secim) > 0;
    if ~any(maske), error('Görüntüde ölçülebilecek renk geçişi yok.'); end
end


function D = kare_uzaklik(X, Y)
    D = max(0, bsxfun(@plus, sum(X.^2, 2), sum(Y.^2, 2).') - 2*(X*Y.'));
end


function en_iyi = kmeans_ilk(X, k, agirlik)
% K-means++ ile üç başlangıç; örneklem hatası en küçük merkezleri seç.
    n = size(X, 1);
    en_iyi_maliyet = inf;
    for tekrar = 1:3
        C = zeros(k, 3);
        C(1, :) = X(randi(n), :);
        d = sum(bsxfun(@minus, X, C(1, :)).^2, 2);
        for j = 2:k
            birikim = cumsum(d);
            sira = find(birikim > rand() * birikim(end), 1);
            if isempty(sira), error('K-means başlangıcı için yeterli farklı renk yok.'); end
            C(j, :) = X(sira, :);
            d = min(d, sum(bsxfun(@minus, X, C(j, :)).^2, 2));
        end
        C = kmeans_adimlari(X, agirlik, C);
        hata = agirlik.' * min(kare_uzaklik(X, C), [], 2);
        if hata < en_iyi_maliyet
            en_iyi = C;
            en_iyi_maliyet = hata;
        end
    end
end


function C = kmeans_adimlari(X, agirlik, C)
% Lloyd güncellemesi: her merkeze atanmış noktaların ağırlıklı ortalaması.
    k = size(C, 1);
    for t = 1:100
        [d, etiket] = min(kare_uzaklik(X, C), [], 2);
        kume_agirligi = accumarray(etiket, agirlik, [k 1]);
        yeni = zeros(k, 3);
        for c = 1:3
            toplam = accumarray(etiket, agirlik .* X(:, c), [k 1]);
            yeni(:, c) = toplam ./ max(kume_agirligi, realmin);
        end
        dolu = kume_agirligi > 0;
        if ~all(dolu)
            [~, sira] = sort(agirlik .* d, 'descend');
            for j = find(~dolu).'
                secim = find(~ismember(X(sira, :), yeni(dolu, :), 'rows'), 1);
                yeni(j, :) = X(sira(secim), :);
                dolu(j) = true;
            end
        end
        degisim = max(abs(yeni(:) - C(:)));
        C = yeni;
        if degisim < 1e-5, break; end
    end
end


function esleme = adaylara_esle(merkez, aday)
% Merkezleri farklı adaylara eşle: toplam kare Lab uzaklığı en küçük olsun.
% Dikdörtgen atama için kısa artırma yolu. Sütun 1 geçici başlangıç düğümü.
    D = kare_uzaklik(merkez, aday);
    [k, m] = size(D);
    u = zeros(k, 1);
    v = zeros(m + 1, 1);
    p = zeros(m + 1, 1);
    for i = 1:k
        p(1) = i;
        once = zeros(m + 1, 1);
        en_kisa = inf(m + 1, 1);
        gezildi = false(m + 1, 1);
        j = 1;
        while true
            gezildi(j) = true;
            satir = p(j);
            s = find(~gezildi);
            d = D(satir, s-1).' - u(satir) - v(s);
            daha_kisa = d < en_kisa(s);
            guncel = s(daha_kisa);
            en_kisa(guncel) = d(daha_kisa);
            once(guncel) = j;
            [artis, siradaki] = min(en_kisa(s));
            u(p(gezildi)) = u(p(gezildi)) + artis;
            v(gezildi) = v(gezildi) - artis;
            en_kisa(s) = en_kisa(s) - artis;
            j = s(siradaki);
            if p(j) == 0, break; end
        end
        while j ~= 1
            onceki = once(j);
            p(j) = p(onceki);
            j = onceki;
        end
    end
    esleme = zeros(k, 1);
    secilen = find(p(2:end) > 0);
    esleme(p(secilen + 1)) = secilen;
end


function de = renk_farki_de00(x, y)
% CIEDE2000: Sharma, Wu ve Dalal (2005), doi:10.1002/col.20070; kL=kC=kH=1.
    a1 = x(:, 2); b1 = x(:, 3);
    a2 = y(:, 2); b2 = y(:, 3);
    c = (hypot(a1, b1) + hypot(a2, b2)) / 2;
    G = 0.5 * (1 - sqrt(c.^7 ./ (c.^7 + 25^7)));
    a1 = (1 + G) .* a1; a2 = (1 + G) .* a2;
    c1 = hypot(a1, b1); c2 = hypot(a2, b2);
    h1 = mod(atan2d(b1, a1), 360); h2 = mod(atan2d(b2, a2), 360);
    h1(c1 == 0) = 0; h2(c2 == 0) = 0;
    notr = c1 == 0 | c2 == 0;
    dh = h2 - h1;
    uzak = abs(dh) > 180 + 1e-12 & ~notr;
    dh(uzak & dh > 0) = dh(uzak & dh > 0) - 360;
    dh(uzak & dh < -180 - 1e-12) = dh(uzak & dh < -180 - 1e-12) + 360;
    dh(notr) = 0;
    dH = 2 * sqrt(c1 .* c2) .* sind(dh / 2);
    L = (x(:, 1) + y(:, 1)) / 2;
    C = (c1 + c2) / 2;
    hs = h1 + h2;
    H = hs / 2;
    H(uzak & hs < 360) = (hs(uzak & hs < 360) + 360) / 2;
    H(uzak & hs >= 360) = (hs(uzak & hs >= 360) - 360) / 2;
    H(notr) = hs(notr);
    T = 1 - 0.17*cosd(H-30) + 0.24*cosd(2*H) + 0.32*cosd(3*H+6) - 0.20*cosd(4*H-63);
    SL = 1 + 0.015*(L-50).^2 ./ sqrt(20 + (L-50).^2);
    SC = 1 + 0.045*C;
    SH = 1 + 0.015*C.*T;
    RT = -2*sqrt(C.^7 ./ (C.^7 + 25^7)) .* sind(60*exp(-((H-275)/25).^2));
    dL = (y(:, 1) - x(:, 1)) ./ SL;
    dC = (c2 - c1) ./ SC;
    dH = dH ./ SH;
    de = sqrt(max(0, dL.^2 + dC.^2 + dH.^2 + RT .* dC .* dH));
end


function gorsel_ozeti(rgb, maske, yeniler, cikti)
% Üst sıra: orijinal, kenar maskesi, K-means.
% Alt sıra: eşit arama, kenar ağırlıklı arama, ağırlıklı K-means.
    [h, w, ~] = size(rgb);
    cizgi = repmat(uint8(255), [h 3 3]);
    ust = cat(2, rgb, cizgi, repmat(maske, [1 1 3]), cizgi, yeniler{1});
    alt = cat(2, yeniler{2}, cizgi, yeniler{3}, cizgi, yeniler{4});
    aralik = repmat(uint8(255), [3 3*w+6 3]);
    imwrite(cat(1, ust, aralik, alt), fullfile(cikti, 'ornek_karsilastirma.png'));
end


function csv_yaz(cikti, kosular, iz_esit, iz_kenar)
    f = fopen(fullfile(cikti, 'kosular.csv'), 'w');
    if f < 0, error('kosular.csv açılamadı.'); end
    kapat = onCleanup(@() fclose(f));
    fprintf(f, ['yontem,renk,tohum,de00_genel,de00_kenar,kullanilan_renk,kabul,' ...
        'arama_degerlendirmesi,palet_sure_s,orneklem_esit_maliyet,orneklem_kenar_maliyet,palet_rgb\n']);
    for i = 1:numel(kosular)
        s = kosular(i);
        rgb = strtrim(sprintf('#%02x%02x%02x ', s.palet_rgb.'));
        fprintf(f, '%s,%d,%d,%.12f,%.12f,%d,%d,%d,%.9f,%.12f,%.12f,%s\n', ...
            s.yontem, s.renk, s.tohum, s.de00_genel, s.de00_kenar, ...
            s.kullanilan_renk, s.kabul, s.arama_degerlendirmesi, s.palet_sure_s, ...
            s.orneklem_esit_maliyet, s.orneklem_kenar_maliyet, rgb);
    end
    clear kapat
    g = fopen(fullfile(cikti, 'arama_izi.csv'), 'w');
    if g < 0, error('arama_izi.csv açılamadı.'); end
    iz_kapat = onCleanup(@() fclose(g)); %#ok<NASGU>
    fprintf(g, 'teklif_sayisi,esit_arama_maliyeti,kenar_arama_maliyeti\n');
    fprintf(g, '%d,%.12f,%.12f\n', [(0:numel(iz_esit)-1).', iz_esit, iz_kenar].');
end

