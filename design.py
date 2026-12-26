import re
M='app/src/main/'
J=M+'java/org/schabi/newpipe/'
R=M+'res/'
def write(p,s):
    import os; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(s)
def edit(p,pattern,new):
    s=open(p,encoding='utf-8').read()
    s,n=re.subn(pattern,new,s)
    if not n: raise SystemExit('Не найдено в '+p+': '+pattern)
    write(p,s)

# Тёмная шапка и фон
for n in ('primary','dark','statusbar'):
    edit(R+'values/colors_services.xml',r'(name="dark_youtube_%s_color">)[^<]*'%n,r'\g<1>#0F0F0F')
edit(R+'values/colors.xml',r'(name="dark_background_color">)[^<]*',r'\g<1>#0F0F0F')

# Вкладки всегда снизу
edit(J+'fragments/MainFragment.java',r'prefs\.getBoolean\(mainTabsPositionKey, \w+\)','true')

# Карточка видео как в YouTube
def text(i,extra,attrs):
    return f'''  <org.schabi.newpipe.views.NewPipeTextView android:id="@+id/{i}"
      android:layout_width="{extra}" android:layout_height="wrap_content" android:ellipsize="end" {attrs}/>
'''
card='''<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:id="@+id/itemRoot" android:layout_width="match_parent" android:layout_height="wrap_content"
    android:paddingBottom="16dp" android:background="?attr/selectableItemBackground"
    android:clickable="true" android:focusable="true">
  <com.google.android.material.imageview.ShapeableImageView android:id="@+id/itemThumbnailView"
      android:layout_width="0dp" android:layout_height="0dp" android:scaleType="centerCrop"
      android:src="@drawable/placeholder_thumbnail_video"
      app:layout_constraintDimensionRatio="16:9" app:layout_constraintTop_toTopOf="parent"
      app:layout_constraintStart_toStartOf="parent" app:layout_constraintEnd_toEndOf="parent"/>
'''
card+=text('itemDurationView','wrap_content','''android:layout_margin="8dp" android:paddingHorizontal="5dp"
      android:background="@drawable/duration_badge" android:textColor="@color/duration_text_color" android:textSize="12sp"
      app:layout_constraintBottom_toBottomOf="@id/itemThumbnailView" app:layout_constraintEnd_toEndOf="@id/itemThumbnailView"''')
card+='''  <com.google.android.material.imageview.ShapeableImageView android:id="@+id/itemUploaderAvatar"
      android:layout_width="36dp" android:layout_height="36dp" android:layout_marginStart="12dp"
      android:layout_marginTop="12dp" android:scaleType="centerCrop" android:visibility="gone"
      app:shapeAppearance="@style/CircleAvatar"
      app:layout_constraintStart_toStartOf="parent" app:layout_constraintTop_toBottomOf="@id/itemThumbnailView"/>
'''
card+=text('itemVideoTitleView','0dp','''android:maxLines="2" android:textAppearance="?textAppearanceListItem"
      android:textSize="16sp" android:fontFamily="sans-serif-medium" android:layout_marginStart="12dp"
      android:layout_marginEnd="12dp" android:layout_marginTop="12dp" app:layout_goneMarginStart="12dp"
      app:layout_constraintStart_toEndOf="@id/itemUploaderAvatar" app:layout_constraintEnd_toEndOf="parent"
      app:layout_constraintTop_toBottomOf="@id/itemThumbnailView"''')
card+=text('itemUploaderView','0dp','''android:lines="1" android:textSize="12sp" android:layout_marginTop="4dp"
      app:layout_constraintStart_toStartOf="@id/itemVideoTitleView" app:layout_constraintEnd_toEndOf="@id/itemVideoTitleView"
      app:layout_constraintTop_toBottomOf="@id/itemVideoTitleView"''')
card+=text('itemAdditionalDetails','0dp','''android:lines="1" android:textSize="12sp"
      app:layout_constraintStart_toStartOf="@id/itemVideoTitleView" app:layout_constraintEnd_toEndOf="@id/itemVideoTitleView"
      app:layout_constraintTop_toBottomOf="@id/itemUploaderView"''')
card+='''  <org.schabi.newpipe.views.AnimatedProgressBar android:id="@+id/itemProgressView"
      style="@style/Widget.AppCompat.ProgressBar.Horizontal" android:layout_width="0dp" android:layout_height="3dp"
      android:progressDrawable="@drawable/progress_youtube_horizontal_light_rounded"
      app:layout_constraintBottom_toBottomOf="@id/itemThumbnailView"
      app:layout_constraintStart_toStartOf="parent" app:layout_constraintEnd_toEndOf="parent"/>
  <ImageView android:id="@+id/itemHandle" android:layout_width="48dp" android:layout_height="36dp"
      android:scaleType="center" android:visibility="gone" app:srcCompat="@drawable/ic_drag_handle"
      app:layout_constraintEnd_toEndOf="parent" app:layout_constraintTop_toBottomOf="@id/itemThumbnailView"/>
</androidx.constraintlayout.widget.ConstraintLayout>
'''
write(R+'layout/list_stream_card_item.xml',card)
write(R+'drawable/duration_badge.xml','<shape xmlns:android="http://schemas.android.com/apk/res/android"><solid android:color="@color/duration_background_color"/><corners android:radius="4dp"/></shape>\n')
edit(R+'values/styles_misc.xml',r'</resources>','    <style name="CircleAvatar"><item name="cornerFamily">rounded</item><item name="cornerSize">50%</item></style>\n</resources>')

# Аватарка канала
write(J+'info_list/holder/StreamCardInfoItemHolder.java','''package org.schabi.newpipe.info_list.holder;

import android.text.TextUtils;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ImageView;

import org.schabi.newpipe.R;
import org.schabi.newpipe.extractor.InfoItem;
import org.schabi.newpipe.extractor.stream.StreamInfoItem;
import org.schabi.newpipe.info_list.InfoItemBuilder;
import org.schabi.newpipe.local.history.HistoryRecordManager;
import org.schabi.newpipe.util.PicassoHelper;

public class StreamCardInfoItemHolder extends StreamInfoItemHolder {
    public StreamCardInfoItemHolder(final InfoItemBuilder infoItemBuilder, final ViewGroup parent) {
        super(infoItemBuilder, R.layout.list_stream_card_item, parent);
    }

    @Override
    public void updateFromItem(final InfoItem infoItem,
                               final HistoryRecordManager historyRecordManager) {
        super.updateFromItem(infoItem, historyRecordManager);
        final ImageView avatar = itemView.findViewById(R.id.itemUploaderAvatar);
        final String url = infoItem instanceof StreamInfoItem
                ? ((StreamInfoItem) infoItem).getUploaderAvatarUrl() : null;
        if (TextUtils.isEmpty(url)) {
            avatar.setVisibility(View.GONE);
        } else {
            avatar.setVisibility(View.VISIBLE);
            PicassoHelper.loadAvatar(url).into(avatar);
        }
    }
}
''')
print('Дизайн применён')
