select cast(month as date) as month, channel, spend_eur from {{ source('raw', 'raw_ad_spend') }}
