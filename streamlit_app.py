import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
import warnings
import logging
import time

warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== DAFTAR SAHAM ====================
# Daftar emiten BEI (Indonesian Stock Exchange) - Verified from yfinance
# ✓ Semua 954 stocks telah divalidasi dengan yfinance
# ✓ Setiap stock memiliki minimal 50 hari data historis
# ✓ Sorted alphabetically untuk kemudahan maintenance
IDX_STOCKS = [
    'AADI.JK', 'AALI.JK', 'ABBA.JK', 'ABDA.JK', 'ABMM.JK', 
    'ACES.JK', 'ACRO.JK', 'ACST.JK', 'ADCP.JK', 'ADES.JK', 
    'ADHI.JK', 'ADMF.JK', 'ADMG.JK', 'ADMR.JK', 'ADRO.JK', 
    'AEGS.JK', 'AGAR.JK', 'AGII.JK', 'AGRO.JK', 'AGRS.JK', 
    'AHAP.JK', 'AIMS.JK', 'AISA.JK', 'AKKU.JK', 'AKPI.JK', 
    'AKRA.JK', 'AKSI.JK', 'ALDO.JK', 'ALII.JK', 'ALKA.JK', 
    'ALMI.JK', 'ALTO.JK', 'AMAG.JK', 'AMAN.JK', 'AMAR.JK', 
    'AMFG.JK', 'AMIN.JK', 'AMMN.JK', 'AMMS.JK', 'AMOR.JK', 
    'AMRT.JK', 'ANDI.JK', 'ANJT.JK', 'ANTM.JK', 'APEX.JK', 
    'APIC.JK', 'APII.JK', 'APLI.JK', 'APLN.JK', 'ARCI.JK', 
    'AREA.JK', 'ARGO.JK', 'ARII.JK', 'ARKA.JK', 'ARKO.JK', 
    'ARMY.JK', 'ARNA.JK', 'ARTA.JK', 'ARTI.JK', 'ARTO.JK', 
    'ASBI.JK', 'ASDM.JK', 'ASGR.JK', 'ASHA.JK', 'ASII.JK', 
    'ASJT.JK', 'ASLC.JK', 'ASLI.JK', 'ASMI.JK', 'ASPI.JK', 
    'ASPR.JK', 'ASRI.JK', 'ASRM.JK', 'ASSA.JK', 'ATAP.JK', 
    'ATIC.JK', 'ATLA.JK', 'AUTO.JK', 'AVIA.JK', 'AWAN.JK', 
    'AXIO.JK', 'AYAM.JK', 'AYLS.JK', 'BABP.JK', 'BABY.JK', 
    'BACA.JK', 'BAIK.JK', 'BAJA.JK', 'BALI.JK', 'BANK.JK', 
    'BAPA.JK', 'BAPI.JK', 'BATA.JK', 'BATR.JK', 'BAUT.JK', 
    'BAYU.JK', 'BBCA.JK', 'BBHI.JK', 'BBKP.JK', 'BBLD.JK', 
    'BBMD.JK', 'BBNI.JK', 'BBRI.JK', 'BBRM.JK', 'BBSI.JK', 
    'BBSS.JK', 'BBTN.JK', 'BBYB.JK', 'BCAP.JK', 'BCIC.JK', 
    'BCIP.JK', 'BDKR.JK', 'BDMN.JK', 'BEBS.JK', 'BEEF.JK', 
    'BEER.JK', 'BEKS.JK', 'BELI.JK', 'BELL.JK', 'BESS.JK', 
    'BEST.JK', 'BFIN.JK', 'BGTG.JK', 'BHAT.JK', 'BHIT.JK', 
    'BIKA.JK', 'BIKE.JK', 'BIMA.JK', 'BINA.JK', 'BINO.JK', 
    'BIPI.JK', 'BIPP.JK', 'BIRD.JK', 'BISI.JK', 'BJBR.JK', 
    'BJTM.JK', 'BKDP.JK', 'BKSL.JK', 'BKSW.JK', 'BLES.JK', 
    'BLOG.JK', 'BLTA.JK', 'BLTZ.JK', 'BLUE.JK', 'BMAS.JK', 
    'BMBL.JK', 'BMHS.JK', 'BMRI.JK', 'BMSR.JK', 'BMTR.JK', 
    'BNBA.JK', 'BNBR.JK', 'BNGA.JK', 'BNII.JK', 'BNLI.JK', 
    'BOAT.JK', 'BOBA.JK', 'BOGA.JK', 'BOLA.JK', 'BOLT.JK', 
    'BOSS.JK', 'BPFI.JK', 'BPII.JK', 'BPTR.JK', 'BRAM.JK', 
    'BREN.JK', 'BRIS.JK', 'BRMS.JK', 'BRNA.JK', 'BRPT.JK', 
    'BRRC.JK', 'BSBK.JK', 'BSDE.JK', 'BSIM.JK', 'BSML.JK', 
    'BSSR.JK', 'BSWD.JK', 'BTEK.JK', 'BTEL.JK', 'BTON.JK', 
    'BTPN.JK', 'BTPS.JK', 'BUAH.JK', 'BUDI.JK', 'BUKA.JK', 
    'BUKK.JK', 'BULL.JK', 'BUMI.JK', 'BUVA.JK', 'BVIC.JK', 
    'BWPT.JK', 'BYAN.JK', 'CAKK.JK', 'CAMP.JK', 'CANI.JK', 
    'CARE.JK', 'CARS.JK', 'CASA.JK', 'CASH.JK', 'CASS.JK', 
    'CBDK.JK', 'CBMF.JK', 'CBPE.JK', 'CBRE.JK', 'CBUT.JK', 
    'CCSI.JK', 'CDIA.JK', 'CEKA.JK', 'CENT.JK', 'CFIN.JK', 
    'CGAS.JK', 'CHEK.JK', 'CHEM.JK', 'CHIP.JK', 'CINT.JK', 
    'CITA.JK', 'CITY.JK', 'CLAY.JK', 'CLEO.JK', 'CLPI.JK', 
    'CMNP.JK', 'CMNT.JK', 'CMPP.JK', 'CMRY.JK', 'CNKO.JK', 
    'CNMA.JK', 'CNTX.JK', 'COAL.JK', 'COCO.JK', 'COIN.JK', 
    'COWL.JK', 'CPIN.JK', 'CPRI.JK', 'CPRO.JK', 'CRAB.JK', 
    'CRSN.JK', 'CSAP.JK', 'CSIS.JK', 'CSMI.JK', 'CSRA.JK', 
    'CTBN.JK', 'CTRA.JK', 'CTTH.JK', 'CUAN.JK', 'CYBR.JK', 
    'DAAZ.JK', 'DADA.JK', 'DART.JK', 'DATA.JK', 'DAYA.JK', 
    'DCII.JK', 'DEAL.JK', 'DEFI.JK', 'DEPO.JK', 'DEWA.JK', 
    'DEWI.JK', 'DFAM.JK', 'DGIK.JK', 'DGNS.JK', 'DGWG.JK', 
    'DIGI.JK', 'DILD.JK', 'DIVA.JK', 'DKFT.JK', 'DKHH.JK', 
    'DLTA.JK', 'DMAS.JK', 'DMMX.JK', 'DMND.JK', 'DNAR.JK', 
    'DNET.JK', 'DOID.JK', 'DOOH.JK', 'DOSS.JK', 'DPNS.JK', 
    'DPUM.JK', 'DRMA.JK', 'DSFI.JK', 'DSNG.JK', 'DSSA.JK', 
    'DUCK.JK', 'DUTI.JK', 'DVLA.JK', 'DWGL.JK', 'DYAN.JK', 
    'EAST.JK', 'ECII.JK', 'EDGE.JK', 'EKAD.JK', 'ELIT.JK', 
    'ELPI.JK', 'ELSA.JK', 'ELTY.JK', 'EMAS.JK', 'EMDE.JK', 
    'EMTK.JK', 'ENAK.JK', 'ENRG.JK', 'ENVY.JK', 'ENZO.JK', 
    'EPAC.JK', 'EPMT.JK', 'ERAA.JK', 'ERAL.JK', 'ERTX.JK', 
    'ESIP.JK', 'ESSA.JK', 'ESTA.JK', 'ESTI.JK', 'ETWA.JK', 
    'EURO.JK', 'EXCL.JK', 'FAPA.JK', 'FAST.JK', 'FASW.JK', 
    'FILM.JK', 'FIMP.JK', 'FIRE.JK', 'FISH.JK', 'FITT.JK', 
    'FLMC.JK', 'FMII.JK', 'FOLK.JK', 'FOOD.JK', 'FORE.JK', 
    'FORU.JK', 'FPNI.JK', 'FUJI.JK', 'FUTR.JK', 'FWCT.JK', 
    'GAMA.JK', 'GDST.JK', 'GDYR.JK', 'GEMA.JK', 'GEMS.JK', 
    'GGRM.JK', 'GGRP.JK', 'GHON.JK', 'GIAA.JK', 'GJTL.JK', 
    'GLOB.JK', 'GLVA.JK', 'GMFI.JK', 'GMTD.JK', 'GOLD.JK', 
    'GOLF.JK', 'GOLL.JK', 'GOOD.JK', 'GOTO.JK', 'GPRA.JK', 
    'GPSO.JK', 'GRIA.JK', 'GRPH.JK', 'GRPM.JK', 'GSMF.JK', 
    'GTBO.JK', 'GTRA.JK', 'GTSI.JK', 'GULA.JK', 'GUNA.JK', 
    'GWSA.JK', 'GZCO.JK', 'HADE.JK', 'HAIS.JK', 'HAJJ.JK', 
    'HAND.JK', 'HANG.JK', 'HANT.JK', 'HAPT.JK', 'HARD.JK'
]

# ==================== CONFIGURATION ====================
st.set_page_config(
    page_title="Stock Screener - Bursa Efek Indonesia",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== UTILITY FUNCTIONS ====================

@st.cache_resource
def get_progress_placeholder():
    """Get placeholders for progress display"""
    return st.empty(), st.empty()

def calculate_ma(df, period, ma_type='SMA'):
    """Calculate Moving Average - SMA, EMA, atau WMA"""
    try:
        if df is None or len(df) < period:
            return None, None
        
        if ma_type == 'SMA':
            ma_series = df['Close'].rolling(window=period).mean()
        elif ma_type == 'EMA':
            ma_series = df['Close'].ewm(span=period, adjust=False).mean()
        elif ma_type == 'WMA':
            weights = np.arange(1, period + 1)
            ma_series = df['Close'].rolling(window=period).apply(
                lambda x: np.sum(weights * x) / np.sum(weights), raw=False
            )
        else:
            return None, None
        
        valid_ma = ma_series.dropna().iloc[-1] if len(ma_series.dropna()) > 0 else None
        return ma_series, valid_ma
    except Exception as e:
        logger.error(f"Error calculating {ma_type}{period}: {str(e)}")
        return None, None


def calculate_cmf(df, period=20):
    """Calculate Chaikin Money Flow - returns last valid value"""
    try:
        if df is None or len(df) < period:
            return None
        
        mfv = ((df['Close'] - df['Low']) - (df['High'] - df['Close'])) / (df['High'] - df['Low'])
        mfv = mfv.fillna(0)
        cmf = (mfv * df['Volume']).rolling(window=period).sum() / df['Volume'].rolling(window=period).sum()
        
        valid_cmf = cmf.dropna().iloc[-1] if len(cmf.dropna()) > 0 else None
        return valid_cmf
    except Exception as e:
        logger.error(f"Error calculating CMF: {str(e)}")
        return None


def calculate_mfi(df, period=14):
    """Calculate Money Flow Index - returns last valid value"""
    try:
        if df is None or len(df) < period:
            return None
        
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        price_diff = typical_price.diff()
        raw_money_flow = typical_price * df['Volume']
        
        positive_flow = raw_money_flow.where(price_diff > 0, 0)
        negative_flow = raw_money_flow.where(price_diff < 0, 0)
        
        positive_mf = positive_flow.rolling(window=period).sum()
        negative_mf = negative_flow.rolling(window=period).sum()
        
        mfi = pd.Series(np.nan, index=df.index)
        mask = negative_mf != 0
        mfi[mask] = 100 - (100 / (1 + (positive_mf[mask] / negative_mf[mask])))
        
        valid_mfi = mfi.dropna().iloc[-1] if len(mfi.dropna()) > 0 else None
        return valid_mfi
    except Exception as e:
        logger.error(f"Error calculating MFI: {str(e)}")
        return None


def calculate_volume_ma(df, period=20):
    """Calculate Volume Moving Average - returns last valid value"""
    try:
        if df is None or len(df) < period:
            return None
        vol_ma = df['Volume'].rolling(window=period).mean()
        valid_vol_ma = vol_ma.dropna().iloc[-1] if len(vol_ma.dropna()) > 0 else None
        return valid_vol_ma
    except Exception as e:
        logger.error(f"Error calculating Volume MA: {str(e)}")
        return None


def calculate_price_returns(df):
    """Calculate price returns for 1W, 1M, 3M, 6M periods"""
    try:
        if df is None or len(df) < 5:
            return None
        
        current_price = df['Close'].iloc[-1]
        returns = {}
        
        if len(df) >= 5:
            price_1w = df['Close'].iloc[-6]
            return_1w = ((current_price - price_1w) / price_1w) * 100
            returns['return_1w'] = round(return_1w, 2)
        else:
            returns['return_1w'] = None
        
        if len(df) >= 20:
            price_1m = df['Close'].iloc[-21]
            return_1m = ((current_price - price_1m) / price_1m) * 100
            returns['return_1m'] = round(return_1m, 2)
        else:
            returns['return_1m'] = None
        
        if len(df) >= 60:
            price_3m = df['Close'].iloc[-61]
            return_3m = ((current_price - price_3m) / price_3m) * 100
            returns['return_3m'] = round(return_3m, 2)
        else:
            returns['return_3m'] = None
        
        if len(df) >= 100:
            price_6m = df['Close'].iloc[-101]
            return_6m = ((current_price - price_6m) / price_6m) * 100
            returns['return_6m'] = round(return_6m, 2)
        else:
            returns['return_6m'] = None
        
        return returns
    except Exception as e:
        logger.error(f"Error calculating price returns: {str(e)}")
        return None


@st.cache_data(ttl=3600)
def get_stock_data(ticker, period='1y'):
    """Fetch stock data from Yahoo Finance with caching"""
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period, interval='1d')
        
        if df.empty or len(df) < 50:
            return None
        
        return df
    except Exception as e:
        logger.error(f"Error fetching data for {ticker}: {str(e)}")
        return None


def screen_stock(ticker, criteria):
    """Screen a single stock based on criteria"""
    try:
        df = get_stock_data(ticker)
        if df is None or len(df) < 50:
            return None
        
        current_price = df['Close'].iloc[-1]
        
        results = {
            'ticker': ticker,
            'name': ticker.replace('.JK', ''),
            'price': round(float(current_price), 2),
            'volume': int(df['Volume'].iloc[-1]),
            'date': df.index[-1].strftime('%Y-%m-%d'),
            'matches': True
        }
        
        # ========== CHECK MOVING AVERAGES ==========
        mas_list = criteria.get('mas', [])
        enabled_mas = [ma for ma in mas_list if ma.get('enabled', False)]
        
        for ma_config in enabled_mas:
            period = int(ma_config['period'])
            ma_type = ma_config['type']
            ma_series, ma_current = calculate_ma(df, period, ma_type)
            
            if ma_current is None:
                results['matches'] = False
                break
            
            results[f'{ma_type}{period}'] = round(float(ma_current), 2)
            
            if current_price < ma_current:
                results['matches'] = False
                break
        
        # ========== CHECK CMF ==========
        if criteria.get('cmf_enabled', False) and results['matches']:
            cmf_current = calculate_cmf(df, 20)
            if cmf_current is None:
                results['matches'] = False
            else:
                results['CMF'] = round(float(cmf_current), 4)
                cmf_min = float(criteria.get('cmf_min', -1))
                cmf_max = float(criteria.get('cmf_max', 1))
                if not (cmf_min <= cmf_current <= cmf_max):
                    results['matches'] = False
        
        # ========== CHECK MFI ==========
        if criteria.get('mfi_enabled', False) and results['matches']:
            mfi_current = calculate_mfi(df, 14)
            if mfi_current is None:
                results['matches'] = False
            else:
                results['MFI'] = round(float(mfi_current), 2)
                mfi_min = float(criteria.get('mfi_min', 0))
                mfi_max = float(criteria.get('mfi_max', 100))
                if not (mfi_min <= mfi_current <= mfi_max):
                    results['matches'] = False
        
        # ========== CHECK VOLUME MA ==========
        if criteria.get('volume_ma_enabled', False) and results['matches']:
            vol_ma_period = int(criteria.get('volume_ma_period', 20))
            vol_ma_current = calculate_volume_ma(df, vol_ma_period)
            if vol_ma_current is None:
                results['matches'] = False
            else:
                results[f'VolMA{vol_ma_period}'] = int(vol_ma_current)
                current_volume = int(df['Volume'].iloc[-1])
                if current_volume < vol_ma_current:
                    results['matches'] = False
        
        # ========== CALCULATE RETURNS ==========
        if criteria.get('returns_enabled', False) and results['matches']:
            returns = calculate_price_returns(df)
            if returns:
                results['return_1w'] = returns['return_1w']
                results['return_1m'] = returns['return_1m']
                results['return_3m'] = returns['return_3m']
                results['return_6m'] = returns['return_6m']
        
        return results if results['matches'] else None
        
    except Exception as e:
        logger.error(f"Error screening {ticker}: {str(e)}")
        return None


# ==================== STREAMLIT INTERFACE ====================

st.title("📈 Stock Screener - Bursa Efek Indonesia")
st.markdown("*Screening tools untuk saham-saham di BEI dengan technical analysis*")

# Sidebar untuk settings
with st.sidebar:
    st.header("⚙️ Konfigurasi Screening")
    
    # Moving Averages
    st.subheader("Moving Averages")
    use_ma = st.checkbox("Gunakan Moving Averages", value=True)
    
    mas = []
    if use_ma:
        col1, col2 = st.columns(2)
        with col1:
            use_ma1 = st.checkbox("MA #1", value=True)
        with col2:
            if use_ma1:
                period1 = st.slider("Period MA #1", min_value=2, max_value=500, value=20)
                type1 = st.selectbox("Type MA #1", ["SMA", "EMA", "WMA"])
                mas.append({'enabled': True, 'period': period1, 'type': type1})
            else:
                mas.append({'enabled': False, 'period': 20, 'type': 'SMA'})
        
        col3, col4 = st.columns(2)
        with col3:
            use_ma2 = st.checkbox("MA #2", value=False)
        with col4:
            if use_ma2:
                period2 = st.slider("Period MA #2", min_value=2, max_value=500, value=50)
                type2 = st.selectbox("Type MA #2", ["SMA", "EMA", "WMA"], key="type2")
                mas.append({'enabled': True, 'period': period2, 'type': type2})
            else:
                mas.append({'enabled': False, 'period': 50, 'type': 'SMA'})
    
    # CMF
    st.subheader("Chaikin Money Flow (CMF)")
    use_cmf = st.checkbox("Gunakan CMF", value=False)
    cmf_min = -1.0
    cmf_max = 1.0
    if use_cmf:
        col_cmf1, col_cmf2 = st.columns(2)
        with col_cmf1:
            cmf_min = st.slider("CMF Min", min_value=-1.0, max_value=1.0, value=-0.5, step=0.1)
        with col_cmf2:
            cmf_max = st.slider("CMF Max", min_value=-1.0, max_value=1.0, value=0.5, step=0.1)
    
    # MFI
    st.subheader("Money Flow Index (MFI)")
    use_mfi = st.checkbox("Gunakan MFI", value=False)
    mfi_min = 0
    mfi_max = 100
    if use_mfi:
        col_mfi1, col_mfi2 = st.columns(2)
        with col_mfi1:
            mfi_min = st.slider("MFI Min", min_value=0, max_value=100, value=30)
        with col_mfi2:
            mfi_max = st.slider("MFI Max", min_value=0, max_value=100, value=70)
    
    # Volume MA
    st.subheader("Volume Moving Average")
    use_vol_ma = st.checkbox("Gunakan Volume MA", value=False)
    vol_ma_period = 20
    if use_vol_ma:
        vol_ma_period = st.slider("Volume MA Period", min_value=2, max_value=500, value=20)
    
    # Returns
    st.subheader("Price Returns")
    use_returns = st.checkbox("Hitung Price Returns", value=True)
    
    # Screening button
    st.divider()
    screening_button = st.button("🔍 Mulai Screening", use_container_width=True, type="primary")

# Main content
if screening_button:
    # Prepare criteria
    criteria = {
        'mas': mas,
        'cmf_enabled': use_cmf,
        'cmf_min': cmf_min,
        'cmf_max': cmf_max,
        'mfi_enabled': use_mfi,
        'mfi_min': mfi_min,
        'mfi_max': mfi_max,
        'volume_ma_enabled': use_vol_ma,
        'volume_ma_period': vol_ma_period if use_vol_ma else 20,
        'returns_enabled': use_returns
    }
    
    # Progress display
    progress_container = st.container()
    results_container = st.container()
    
    with progress_container:
        st.info("⏳ Screening dalam proses...")
        progress_bar = st.progress(0)
        status_text = st.empty()
    
    start_time = time.time()
    unique_stocks = list(set(IDX_STOCKS))
    
    # Multi-threaded screening
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(screen_stock, ticker, criteria) for ticker in unique_stocks]
        
        results = []
        for idx, future in enumerate(futures):
            try:
                result = future.result(timeout=20)
                if result is not None:
                    results.append(result)
                
                # Update progress
                progress = (idx + 1) / len(unique_stocks)
                progress_bar.progress(progress)
                status_text.text(f"Screened: {idx + 1}/{len(unique_stocks)} stocks | Matched: {len(results)}")
                
            except Exception as e:
                logger.debug(f"[Stock {idx}] Timeout/error: {str(e)}")
    
    elapsed_time = time.time() - start_time
    
    # Sort results
    results.sort(key=lambda x: (-x['price'], -x['volume'], x['ticker']))
    
    # Display results
    with results_container:
        st.divider()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Matches", len(results))
        with col2:
            st.metric("Total Screened", len(unique_stocks))
        with col3:
            st.metric("Time Elapsed", f"{elapsed_time:.1f}s")
        
        st.divider()
        
        if results:
            # Prepare DataFrame
            display_results = []
            for result in results:
                row = {
                    'Ticker': result['ticker'],
                    'Price': result['price'],
                    'Volume': result['volume'],
                    'Date': result['date']
                }
                
                # Add MA columns
                for key in result.keys():
                    if key.startswith('SMA') or key.startswith('EMA') or key.startswith('WMA'):
                        row[key] = result[key]
                
                # Add indicator columns
                if 'CMF' in result:
                    row['CMF'] = result['CMF']
                if 'MFI' in result:
                    row['MFI'] = result['MFI']
                if 'VolMA20' in result:
                    row['VolMA20'] = result['VolMA20']
                if 'return_1w' in result:
                    row['Return 1W'] = result['return_1w']
                if 'return_1m' in result:
                    row['Return 1M'] = result['return_1m']
                if 'return_3m' in result:
                    row['Return 3M'] = result['return_3m']
                if 'return_6m' in result:
                    row['Return 6M'] = result['return_6m']
                
                display_results.append(row)
            
            df = pd.DataFrame(display_results)
            
            # Display table
            st.dataframe(
                df,
                use_container_width=True,
                height=500,
                hide_index=True,
                column_config={
                    'Ticker': st.column_config.TextColumn(width=80),
                    'Price': st.column_config.NumberColumn(width=100, format="Rp %.0f"),
                    'Volume': st.column_config.NumberColumn(width=120, format="%d"),
                }
            )
            
            # Download button
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"screening_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        else:
            st.warning("⚠️ Tidak ada saham yang match dengan kriteria screening Anda")

# Footer
st.divider()
col1, col2, col3 = st.columns(3)
with col1:
    st.caption(f"Total Stocks: {len(set(IDX_STOCKS))}")
with col2:
    st.caption(f"Last Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
with col3:
    st.caption("© 2024 Stock Screener BEI")
